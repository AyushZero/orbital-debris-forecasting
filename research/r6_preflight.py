"""Approval draft. Fixed development inputs only, no reserve reader or execution switch."""
import hashlib,json,platform
from pathlib import Path
from importlib.metadata import version
import numpy as np
import pandas as pd
import torch
from sgp4.api import Satrec,WGS72
from sgp4.omm import initialize
from research.cloud_memory import Memory,evolve,inputs,event
from research.cloud_memory_train import OUT as WEIGHTS,BASE
from research.native_elements import K,J

OUT=Path('results/r6-protocol-v1')
FOLDS=('both2009','cosmos1408','fengyun')

def paired(primary,ref):
    """Difference of medians. Resample the same IDs in both arms."""
    x,y=np.asarray(primary,float),np.asarray(ref,float)
    if x.ndim!=1 or x.shape!=y.shape or not len(x) or not np.isfinite([x,y]).all():
        raise ValueError('Expected complete penalized pairs')
    rng=np.random.default_rng(606)
    delta=[]
    for _ in range(100):
        i=rng.integers(len(x),size=(100,len(x)))
        delta.extend(np.median(x[i],1)-np.median(y[i],1))
    lo,hi=np.percentile(delta,[2.5,97.5])
    return dict(delta=np.median(x)-np.median(y),low=lo,high=hi,
                wins=int(sum(x<y)),ties=int(sum(x==y)),
                tail_ok=bool(np.percentile(x,90)<=1.05*np.percentile(y,90)))

def issued(times,created):
    """UTC integer microseconds. Return cutoff and eligible distinct epochs."""
    day=86400000000
    cutoff=min(times)+14*day
    past=sorted({t for t,c in zip(times,created,strict=True) if max(t,c)<=cutoff})
    return cutoff,past if len(past)>=3 and past[-1]-past[0]>=7*day else []

def nearest(times,cutoff,h):
    day=86400000000
    target=cutoff+h*day
    return min((t for t in times if abs(t-target)<=day),key=lambda t:(abs(t-target),t),default=None)

def native(sats):
    """Numeric WGS72 mean elements from OMM initialization, never truncate IDs."""
    i,o,e,w,m,n,b=torch.tensor([[s.inclo,s.nodeo,s.ecco,s.argpo,s.mo,s.no_kozai,s.bstar]
                                 for s in sats],dtype=torch.double).T
    a=(K/n)**(2/3)
    j=.75*J*(3*i.cos().square()-1)/(1-e*e)**1.5
    h=j/a.square()
    a1=a*(1-h/3-h*h-134*h**3/81)
    n=n/(1+j/a1.square())
    if (2*np.pi/n>=225).any():raise ValueError('unsupported deep-space orbit')
    return torch.stack([i,o,e,w,m,n,(K/n)**(2/3),b],1)

def synthetic():
    row=dict(NORAD_CAT_ID='123456',OBJECT_ID='2001-001A',EPOCH='2020-01-01T00:00:00.000000',
        CLASSIFICATION_TYPE='U',EPHEMERIS_TYPE='0',ELEMENT_SET_NO='1',REV_AT_EPOCH='1',
        ARG_OF_PERICENTER='20',BSTAR='0.000123',ECCENTRICITY='0.002',INCLINATION='80',
        MEAN_ANOMALY='50',MEAN_MOTION='15.1',MEAN_MOTION_DOT='0',MEAN_MOTION_DDOT='0',
        RA_OF_ASC_NODE='40')
    a=Satrec()
    initialize(a,row,WGS72)
    assert a.satnum==123456 and a.sgp4_tsince(0)[0]==0
    b=Satrec()
    initialize(b,dict(row,NORAD_CAT_ID='12345'),WGS72)
    np.testing.assert_equal(a.sgp4_tsince(43200)[1],b.sgp4_tsince(43200)[1])
    torch.testing.assert_close(native([a]),native([b]))

def shared(x,anchors,folds):
    values=[]
    for fold in folds:
        fit=json.loads((WEIGHTS/f'{fold}.json').read_text())
        X=((x-x.new_tensor(fit['mu']))/x.new_tensor(fit['sd'])).clamp(-4,4)
        assert len(fit['nets']['shared'])==5
        for weights in fit['nets']['shared']:
            net=Memory('shared')
            net.load_state_dict({k:x.new_tensor(v) for k,v in weights.items()})
            values.append(net.eval()(X,anchors))
    return torch.stack(values).mean(0)

@torch.no_grad()
def main():
    torch.set_num_threads(1)
    synthetic()
    a=pd.read_csv('results/r12-v1/objects.csv',dtype={'id':str})
    b=pd.read_csv('results/r3-v1/objects.csv',dtype={'id':str})
    keys=['panel','cloud','id','h']
    df=a.merge(b[keys+['least_squares','exposure','decay']],on=keys,validate='1:1')
    assert len(df)==len(a)==len(b)==16102
    inputs_used=[]
    for panel in ['original','sync']:
        path=BASE/f'{panel}.json'
        inputs_used.append(path)
        rows=json.loads(path.read_text())
        for fold in FOLDS:
            group=[r for r in rows if event(r['cloud'])==fold]
            assert set(json.loads((WEIGHTS/f'{fold}.json').read_text())['ids']).isdisjoint(r['id'] for r in group)
            s,x,u=inputs(group)
            sats=[Satrec.twoline2rv(*r['history'][-1],WGS72) for r in group]
            torch.testing.assert_close(native(sats),s,rtol=1e-12,atol=1e-12)
            z=shared(x,u,[fold])
            for h in [30,90,180]:
                path=BASE/f'{panel}_{h}d.npz'
                inputs_used.append(path)
                k=[i for i,r in enumerate(group) if str(h) in r['targets']]
                ids=[group[i]['id'] for i in k]
                with np.load(path) as data:
                    j=pd.Index(data['ids']).get_indexer(ids)
                    assert min(j)>=0
                    d=(data['times'][j]-np.array([group[i]['times'][-1] for i in k]))/86400
                    p,_,ok=evolve(s[k],s.new_tensor(d),z[k])
                    err=np.where(ok,np.linalg.norm(p.numpy()-data['reference'][j,:3],axis=1),20000)
                expected=df[(df.panel==panel)&(df.h==h)].set_index('id').loc[ids,'shared']
                np.testing.assert_allclose(err,expected,rtol=0,atol=1e-5)
    models=['shared','sgp4','least_squares','anchored','calibrated','exposure','decay','trend','adaptive']
    result=[]
    for (panel,h),g in df.groupby(['panel','h']):
        for label,t in [('all',g),*g.groupby('cloud')]:
            for name in models:
                result.append(dict(panel=panel,h=h,cloud=label,model=name,n=len(t),
                    median=t[name].median(),p90=t[name].quantile(.9),wins=(t[name]<t.sgp4).sum()))
    files=inputs_used+[Path('results')/v/'objects.csv' for v in ['r12-v1','r3-v1']]
    for fold in FOLDS:
        files.extend([WEIGHTS/f'{fold}.json',Path('results/cloud-ident-v1')/f'{fold}_individual.json',
                      Path('results/cloud-phase-v1')/f'{fold}_point.json'])
    files.extend(Path('research')/(n+'.py') for n in ('cloud_memory','native_elements','raw_orbit','cloud_area',
        'cloud_joint','cloud_density','cloud_joint_env','cloud_atmosphere','cloud_cal_score','cloud_alt_audit',
        'r3_controls','r6_preflight'))
    files.extend(map(Path,['data/raw/gfz-energy-v2.txt','results/cloud-alt-v1/detail.csv',
        'results/r12-v1/quarantine.csv','results/r12-v1/queries.csv']))
    manifest=dict(status='draft awaiting discussion, no validation authorization',python=platform.python_version(),
       packages={n:version(n) for n in ['numpy','pandas','torch','sgp4','pymsis']},
       hashes={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(files))})
    OUT.mkdir(exist_ok=False)
    pd.DataFrame(result).to_csv(OUT/'development.csv',index=False,mode='x')
    with (OUT/'draft.json').open('x') as f:json.dump(manifest,f,indent=2)
    print(len(manifest['hashes']),'draft hashes')
if __name__=='__main__':main()
