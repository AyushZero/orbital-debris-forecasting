"""Paired precision audit. All distances in km, clocks in seconds."""
import argparse
from itertools import combinations
import hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd
from orbital_lab.conjunction import screen
from research.precise_predict import TIMES,LEADS,DAYS
from research.precise_reference import T

PRED=Path('results/precise-predict-v1')
REF=Path('results/precise-ref-v1')
METHODS=('sgp4','shared','regression','near')


def norm(x):
    return np.linalg.norm(x,axis=-1)


def components(actual,predicted):
    r=actual[:3]
    v=actual[3:]
    radial=r/norm(r)
    normal=np.cross(r,v)
    normal/=norm(normal)
    along=np.cross(normal,radial)
    err=predicted[:3]-r
    return dict(km=norm(err),radial=err@radial,along=err@along,normal=err@normal)


def minimum(y,t):
    hit=screen(np.ascontiguousarray(y),t-t[0],20000.)
    if len(hit)!=1:
        raise ValueError('Missing minimum')
    return hit[0]


def evaluate(out):
    out.mkdir(exist_ok=False)
    assert hashlib.sha256((PRED/'predictions.npz').read_bytes()).hexdigest()==(PRED/'sha256').read_text()
    with np.load(PRED/'predictions.npz') as archive:
        models={k:archive[k] for k in METHODS}
    with np.load(REF/'reference.npz') as archive:
        refs={k:archive[k] for k in archive.files}
    np.testing.assert_array_equal(T[::6],TIMES)
    ledger=json.loads((PRED/'ledger.json').read_text())
    index={}
    errors=[]
    for r in ledger:
        if not r['ok']:
            continue
        sat=r['sat']
        day=r['date']
        i=r['index']
        index[day,sat,r['lead']]=i
        truth=refs[sat+'_'+day][::6]
        assert r['origin']<=r['clock']-r['lead']*86400
        for m,ys in models.items():
            y=ys[i]
            if not np.isfinite(y).all():
                assert m=='near' and r['gp_epoch'] is None
                continue
            record=components(truth[60],y[60])
            near=models['near'][i,60,:3]
            record.update(arc_median=np.median(norm(y[:,:3]-truth[:,:3])),
                proxy=norm(near-y[60,:3]),age_h=(r['clock']-r['origin'])/3600)
            errors.append(dict(sat=sat,date=day,lead=r['lead'],model=m,**record))
    df=pd.DataFrame(errors)
    df.to_csv(out/'objects.csv',index=False)
    pairs=[]
    base=[]
    for day in map(str,DAYS):
        for a,b in combinations('ABC',2):
            y=np.stack([refs[k+'_'+day] for k in [a,b]],axis=1)
            ref=minimum(y,T)
            coarse=minimum(y[::6],TIMES)
            base.append(dict(date=day,pair=a+b,km=ref['km'],t=ref['t'],edge=ref['edge'],speed=ref['speed'],
                             sampling_km=coarse['km']-ref['km'],sampling_s=coarse['t']-ref['t']))
            for lead in LEADS:
                if (day,a,lead) not in index or (day,b,lead) not in index:
                    continue
                ids=[index[day,k,lead] for k in [a,b]]
                for m,ys in models.items():
                    data=ys[ids].transpose(1,0,2)
                    if not np.isfinite(data).all():
                        continue
                    r=minimum(data,TIMES)
                    err=data[60,:,:3]-y[360,:,:3]
                    pairs.append(dict(**base[-1],lead=lead,model=m,pred_km=r['km'],pred_t=r['t'],
                        pred_edge=r['edge'],miss_error=abs(r['km']-ref['km']),time_error=abs(r['t']-ref['t']),
                        relative=norm(err[1]-err[0]),quadrature=norm(err.ravel())))
    pdf=pd.DataFrame(pairs)
    pdf.to_csv(out/'pairs.csv',index=False)
    pd.DataFrame(base).to_csv(out/'windows.csv',index=False)
    summary=df.groupby([df.sat=='S1A','lead','model']).agg(n=('km','size'),median=('km','median'),
        mean=('km','mean'),p90=('km',lambda x:x.quantile(.9)),arc=('arc_median','median'))
    summary.to_csv(out/'summary.csv')
    print(summary.loc[False].round(3))
    print(pd.DataFrame(base).groupby('pair').km.describe())
    print(pdf.query("pair=='AC'").groupby(['lead','model'])[['miss_error','time_error','relative']].median().round(3))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    evaluate(cli.parse_args().out)
