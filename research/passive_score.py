"""Common-day range errors and 3-D center scores. No object pooling by pass count."""
from pathlib import Path
import numpy as np
import pandas as pd
from research.passive_reference import DEST,OUT

PRED=Path('results/passive-predict-v1')
SCORE=Path('results/passive-score-v1')
MODELS=['shared','regression','sgp4']


def norm(a):
    return np.linalg.norm(a,axis=-1)


def two_way(p,a,b):
    return (norm(p-a)+norm(p-b))/2


def score(kind,predictions=PRED,observations=OUT,reference=DEST):
    meta=pd.read_csv(predictions/f'{kind}_ledger.csv',float_precision='round_trip')
    df=meta[meta.eligible].reset_index(drop=True)
    assert np.array_equal(df.idx,np.arange(len(df)))
    idx=df.i.to_numpy()
    with np.load(predictions/f'{kind}.npz') as data:
        pred={m:data[m] for m in data.files}
    if kind=='laser':
        passes=pd.read_csv(observations/'passes.csv',dtype={'site':str})
        df['station']=passes[passes.usable].site.to_numpy()[idx]
        with np.load(observations/'geometry.npz') as geo:
            np.testing.assert_array_equal(df.t,geo['bounce'][idx])
            a,b,target=(geo[k][idx] for k in ['tx','rx','range_km'])
        err={m:two_way(p,a,b)-target for m,p in pred.items()}
        df['signed_base']=err['sgp4']
    else:
        target=pd.read_csv(reference/'centers.csv')[['px','py','pz']].to_numpy()[idx]
        err={m:norm(p-target) for m,p in pred.items()}
    for m,x in err.items():
        df[m]=abs(x)
    assert np.isfinite(df[MODELS].to_numpy()).all()
    df['win']=df.shared<df.sgp4
    df['delta']=df.shared-df.sgp4
    df['vs_reg']=df.shared-df.regression
    # +/-30 m observation perturbation can change a paired absolute difference by <=60 m.
    df['robust_win']=df.delta<-.06
    df['robust_loss']=df.delta>.06
    q=pred['proxy']
    proxy_win=norm(pred['shared']-q)<norm(pred['sgp4']-q)
    if kind=='laser':
        proxy_win=abs(err['shared']-err['proxy'])<abs(err['sgp4']-err['proxy'])
    df['flip']=np.where(np.isfinite(df.proxy),df.win!=proxy_win,np.nan)
    df['day']=pd.to_datetime(df.t,unit='s',utc=True).dt.strftime('%Y-%m-%d')
    return df


def balanced(df):
    daily=df.groupby(['lead','sat','day'])[MODELS+['delta','vs_reg','win','robust_win','robust_loss']].median()
    return daily.groupby(['lead','sat']).median()


def run(out=SCORE,predictions=PRED,observations=OUT,reference=DEST):
    out.mkdir(exist_ok=False)
    for kind in ['laser','orbit']:
        df=score(kind,predictions,observations,reference)
        df.to_csv(out/f'{kind}.csv',index=False)
        g=df.groupby(['lead','sat'])
        table=balanced(df)[MODELS+['delta','vs_reg']].join(g.agg(
            n=('i','size'),days=('day','nunique'),wins=('win','sum'),flips=('flip','sum'),
            matched=('flip','count'),p90=('shared',lambda v:v.quantile(.9)),
            base90=('sgp4',lambda v:v.quantile(.9))))
        table.to_csv(out/f'{kind}_objects.csv')
        passive=df[df.sat!='envisat']
        def mean(frame):
            return balanced(frame)[MODELS+['delta','vs_reg']].groupby('lead').mean()
        primary=mean(passive)
        primary.to_csv(out/f'{kind}_balanced.csv')
        print(kind,primary.round(4).to_string())
        print(table.delta.unstack().round(3))
        rows=[]
        for tag,column in [('month',passive.day.str[:7])]+([('site',passive.station)] if kind=='laser' else []):
            for omit in column.unique():
                rows.append(mean(passive[column!=omit]).assign(tag=tag,omit=omit))
        sensitivity=pd.concat(rows)
        sensitivity.to_csv(out/f'{kind}_sensitivity.csv')


if __name__=='__main__':
    run()
