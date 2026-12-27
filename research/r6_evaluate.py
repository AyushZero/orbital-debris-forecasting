"""Pure R6 protocol on supplied records. No validation file paths."""
from datetime import datetime,timezone,timedelta
from collections import defaultdict,Counter
import json,hashlib
import numpy as np
from sgp4.api import Satrec,WGS72
from sgp4.omm import initialize
from research.r6_preflight import issued,nearest,paired,native
from research.r6_models import DAY,predict

H=(30,90,180)
ORIGIN=datetime(1970,1,1)
FIELDS='INCLINATION ECCENTRICITY RA_OF_ASC_NODE ARG_OF_PERICENTER MEAN_ANOMALY MEAN_MOTION BSTAR MEAN_MOTION_DOT MEAN_MOTION_DDOT'.split()

def instant(text):
    if not text or ('.' in text and len(text.split('.')[1].split('+')[0].split('-')[0].rstrip('Z').rstrip('0'))>6):
        raise ValueError('missing timestamp or unsupported sub-microsecond precision')
    d=datetime.fromisoformat(text.replace('Z','+00:00'))
    if d.tzinfo:d=d.astimezone(timezone.utc).replace(tzinfo=None)
    return (d-ORIGIN)//timedelta(microseconds=1)

def decode_omm(row):
    fields=dict(row)
    for k,v in [('REF_FRAME','TEME'),('TIME_SYSTEM','UTC'),('MEAN_ELEMENT_THEORY','SGP4'),('CENTER_NAME','EARTH')]:
        if fields.get(k,v)!=v:raise ValueError('unsupported frame or theory')
    fields['EPOCH']=(ORIGIN+timedelta(microseconds=instant(fields['EPOCH']))).isoformat(timespec='microseconds')
    if not np.isfinite([float(fields[k]) for k in FIELDS]).all():raise ValueError('nonfinite')
    if not 0<=float(fields['ECCENTRICITY'])<1 or float(fields['MEAN_MOTION'])<=0:raise ValueError('elements')
    sat=Satrec()
    initialize(sat,fields,WGS72)
    if sat.satnum!=int(fields['NORAD_CAT_ID']):raise ValueError('identity')
    status,p,v=sat.sgp4_tsince(0.)
    if status or not np.isfinite([p,v]).all():raise ValueError('invalid epoch')
    return sat,p

def revision(rows,last):
    date=(max if last else min)(c for c,r in rows)
    versions=[r for c,r in rows if c==date]
    if len({tuple(float(r[k]) for k in FIELDS) for r in versions})!=1:
        raise ValueError('conflicting revision')
    return decode_omm(versions[0])

def ledger(rows,ids,family):
    grouped={key:[] for key in ids}
    for r in rows:
        required=['OBJECT_ID','NORAD_CAT_ID','EPOCH','CREATION_DATE','CLASSIFICATION_TYPE',
                  'ELEMENT_SET_NO','EPHEMERIS_TYPE','REV_AT_EPOCH',*FIELDS]
        if not all(k in r for k in required):raise ValueError('missing OMM columns')
        key=r['NORAD_CAT_ID']
        if key not in grouped or not r['OBJECT_ID'].startswith(family) or r.get('OBJECT_TYPE','DEBRIS')!='DEBRIS':
            raise ValueError('membership mismatch')
        grouped[key].append(r)
    records=[]; cases=[]
    for key in sorted(ids,key=int):
        data=grouped[key]
        out=dict(id=key,rows=len(data),status='no_history',targets={})
        records.append(out)
        if not data:continue
        if len({r['OBJECT_ID'] for r in data})!=1:raise ValueError('ambiguous identity')
        epochs=defaultdict(list)
        for r in data:epochs[instant(r['EPOCH'])].append((instant(r['CREATION_DATE']),r))
        end,past=issued([t for t in epochs for _ in epochs[t]],[c for t in epochs for c,r in epochs[t]])
        out.update(cutoff=end,late=sum(c>end for t in epochs if t<=end for c,r in epochs[t]),
                   first=min(epochs),last=max(epochs),prefix=past)
        if not past:
            out['status']='short_or_late'
            continue
        try:
            sats=[revision([(c,r) for c,r in epochs[t] if c<=end],True)[0] for t in past]
            if not np.isfinite(native(sats).numpy()).all():raise ValueError('invalid native state')
        except (ValueError,OverflowError,TypeError) as e:
            out['status']='invalid_prefix: '+str(e)
            continue
        out['status']='eligible'
        labels={}
        for h in H:
            t=nearest(epochs,end,h)
            if t is None:
                out['targets'][h]='no_later_record' if max(epochs)<end+(h-1)*DAY else 'gap'
                continue
            try:
                _,p=revision(epochs[t],False)
            except (ValueError,OverflowError,TypeError) as e:
                out['targets'][h]=dict(epoch=t,invalid=str(e))
                continue
            labels[h]=(t,p)
            out['targets'][h]=dict(epoch=t,offset_days=(t-end)/DAY-h,valid=True)
        if labels:cases.append((key,sats,past,labels))
    return records,cases

def dump(path,obj):
    data=json.dumps(obj,indent=2,allow_nan=False,default=lambda x:x.item()).encode()
    with path.open('xb') as f:f.write(data)
    return hashlib.sha256(data).hexdigest()

def score(states,truth):
    out={}
    for name,(p,ok) in states.items():
        valid=bool(ok and np.isfinite(p).all())
        out[name]=dict(valid=valid,km=float(np.linalg.norm(np.subtract(p,truth))) if valid else 20000.)
    return out

def summarize(rows,h):
    g=[r for r in rows if r['h']==h]
    result=dict(n=len(g),decision='descriptive' if g else 'unavailable')
    if not g:return result
    models={}
    for name in ['shared','least_squares','sgp4','anchored']:
        a=[r for r in g if name in r['models']]
        if not a:continue
        x=np.array([r['models'][name]['km'] for r in a])
        ok=np.array([r['models'][name]['valid'] for r in a])
        ref=np.array([r['models']['sgp4']['km'] for r in a])
        models[name]=dict(n=len(a),failures=sum(~ok),extremes=sum(ok&(x>10000)),
             mean=x.mean(),capped_mean=np.minimum(20000,x).mean(),median=np.median(x),
             p90=np.percentile(x,90),wins=sum(x<ref),ties=sum(x==ref),losses=sum(x>ref))
    result['models']=models
    comparisons={}
    for control in ('sgp4','least_squares'):
        x,y=[np.array([r['models'][name]['km'] for r in g]) for name in ('shared',control)]
        common=np.array([all(r['models'][name]['valid'] for name in ('shared',control)) for r in g])
        comp=dict(common_n=sum(common),common_delta=np.median(x[common])-np.median(y[common]) if common.any() else None,
            losses=sum(x>y),wins=sum(x<y),ties=sum(x==y),delta=np.median(x)-np.median(y))
        if h==30:
            comp.update(paired(x,y))
            comp['pass']=bool(comp['delta']<0 and comp['high']<0 and comp['tail_ok'] and
                          models['shared']['failures']<=models[control]['failures'])
        comparisons[control]=comp
    result['comparisons']=comparisons
    if h==30 and len(g)>=30:
        result['decision']='within_family_gate_pass' if all(v['pass'] for v in comparisons.values()) else 'gate_failed'
    for live in (False,True):
        subset=[r for r in g if r['radius'] is not None and (not live or r['models']['shared']['valid'])]
        if subset:
            radii=np.array([r['radius'] for r in subset])
            diff=np.array([r['models']['shared']['km'] for r in subset])-radii
            result['coverage_live' if live else 'coverage_all']=dict(n=len(subset),
                coverage=np.mean(diff<=0),median_radius=np.median(radii),loss=np.maximum(.8*diff,-.2*diff).mean())
    return result

def evaluate(rows,ids,family,out):
    records,cases=ledger(rows,ids,family)
    digest=dump(out/'eligibility.json',records)
    results=[]
    for key,sats,times,labels in cases:
        for h,states,r in predict(sats,times,{h:t for h,(t,p) in labels.items()}):
            results.append(dict(id=key,h=h,radius=r,models=score(states,labels[h][1])))
    assert len(results)==sum(len(c[-1]) for c in cases)
    availability={}
    for h in H:
        availability[h]=dict(Counter(
            v if isinstance(v,str) else ('matched' if v.get('valid') else 'invalid_reference')
            for r in records if h in r['targets'] for v in [r['targets'][h]]))
    summary=dict(eligibility_sha256=digest,counts=dict(Counter(r['status'] for r in records)),
        availability=availability,
        objects_sha256=dump(out/'objects.json',results),horizons={h:summarize(results,h) for h in H})
    dump(out/'summary.json',summary)
    return summary
