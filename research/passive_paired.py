"""Compare laser-only ranking with full position at the same pass and forecast origin."""
from pathlib import Path
import numpy as np
import pandas as pd
from research.passive_score import norm,two_way,MODELS,balanced

ROOT=Path('results')
OBS=ROOT/'passive-observations-v3'
REF=ROOT/'passive-reference-v3'
PRED=ROOT/'passive-predict-v3'
SCORE=ROOT/'passive-score-v3'


def run(out):
    out.mkdir(exist_ok=False)
    label=pd.read_csv(REF/'checks.csv',float_precision='round_trip')
    assert label.i.is_unique
    score=pd.read_csv(SCORE/'laser.csv',float_precision='round_trip')
    joint=score.merge(label[['i','px','py','pz','residual_m']],on='i',validate='m:1')
    target=joint[['px','py','pz']].to_numpy()
    ids=joint.i.to_numpy()
    idx=joint.idx.to_numpy(int)
    with np.load(OBS/'geometry.npz') as geo,np.load(PRED/'laser.npz') as forecasts:
        a,b,truth=(geo[k][ids] for k in ('tx','rx','range_km'))
        np.testing.assert_array_equal(joint.t,geo['bounce'][ids])
        for m in MODELS:
            pos=forecasts[m][idx]
            joint[m+'_xyz']=norm(pos-target)
            joint[m+'_proj']=abs(two_way(pos,a,b)-two_way(target,a,b))
            np.testing.assert_allclose(abs(two_way(pos,a,b)-truth),joint[m],atol=1e-9)
            assert np.all(joint[m+'_proj']<=joint[m+'_xyz']+1e-8)
    joint['xyz_win']=joint.shared_xyz<joint.sgp4_xyz
    joint['proj_win']=joint.shared_proj<joint.sgp4_proj
    joint['rank_change']=joint.win!=joint.xyz_win
    joint['projection_change']=joint.proj_win!=joint.xyz_win
    joint['obs_change']=joint.win!=joint.proj_win
    joint.to_csv(out/'passes.csv',index=False)
    rate=joint.groupby('lead').agg(n=('i','size'),xyz_wins=('xyz_win','sum'),
        flips=('rank_change','sum'),geometry=('projection_change','sum'),obs=('obs_change','sum'))
    rate.to_csv(out/'ranks.csv')
    print(rate)
    names=[m+'_xyz' for m in MODELS]+MODELS
    daily=joint.groupby(['lead','sat','day'])[names].median()
    obj=daily.groupby(['lead','sat']).median()
    obj.to_csv(out/'objects.csv')
    print(obj.groupby('lead').mean().round(4))
    # Keep exactly the same laser passes but switch to an orbit-estimate position metric.
    sensitivity=[]
    for field in ['day','station']:
        group=joint.day.str[:7] if field=='day' else joint.station
        for omit in group.unique():
            a=joint[group!=omit].groupby(['lead','sat','day'])[names].median()
            z=a.groupby(['lead','sat']).median().groupby('lead').mean()
            sensitivity.append(z.assign(field=field,omit=omit))
    pd.concat(sensitivity).to_csv(out/'sensitivity.csv')
    print('sites',score.station.nunique(),'matched',joint.i.nunique())


if __name__=='__main__':
    run(ROOT/'passive-paired-v1')
