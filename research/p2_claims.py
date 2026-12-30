"""Recompute supporting scientific claims from authorized development ledgers only."""
import json,hashlib
from pathlib import Path
import pandas as pd
import numpy as np
from research.p2_verify import digest
from research.p1_replay import H

ROOT=Path('results')
MODELS=['shared','regression','sgp4']

def evidence(name):
    catalog=pd.read_csv(ROOT/f'{name}-evidence-v1.csv')
    allowed=['data/raw/precise-pair-v1/','data/raw/sentinel-precise/','data/raw/passive-slr-v1/',
             'results/precise-','results/passive-']
    bad=[]
    for r in catalog.itertuples():
        path=Path(r.Path.replace(chr(92),'/'))
        if '..' in path.parts or not any(path.as_posix().startswith(s) for s in allowed):
            raise ValueError('Unexpected evidence path')
        if not path.is_file() or digest(path)!=r.Hash.lower():bad.append(str(path))
    if bad:raise ValueError(('Unverified prior evidence',bad[:5]))
    return len(catalog)

def run(out=ROOT/'p2-claims-v1'):
    records=[];sources={}
    def read(name):
        path=ROOT/name
        sources[name]=digest(path)
        return pd.read_csv(path,float_precision='round_trip')
    counts={k:evidence(k) for k in ('passive','precise')}
    for name in ('laser','orbit'):
        d=read(f'passive-score-v3/{name}.csv')
        nonactive=d[d.sat!='envisat']
        assert set(nonactive.sat)=={'larets','starlette','stella'}
        a=nonactive.groupby(['lead','sat','day'])[MODELS].median().groupby(['lead','sat']).median().groupby('lead').mean()
        b=read(f'passive-score-v3/{name}_balanced.csv').set_index('lead')
        np.testing.assert_allclose(a,b[MODELS],rtol=1e-12)
        for h in H:records.append(dict(panel=name,h=h,**a.loc[h].to_dict()))
    data=read('precise-score-v1/objects.csv')
    for h in H:
        a=data[data.sat.isin(['A','B','C'])&(data.lead==h)&data.model.isin(MODELS)]
        b=a.pivot(index=['sat','date'],columns='model',values='km')
        assert not b.isna().any().any()
        records.append(dict(panel='Swarm',h=h,**b.median().to_dict()))
    pairs=read('attribution-v1/paired.csv')
    assert len(pairs)==16102 and not pairs.duplicated(['panel','id','h']).any()
    original=read('attribution-v1/summary.csv').set_index(['panel','h'])
    for (panel,h),d in pairs.groupby(['panel','h']):
        med=d[MODELS].median()
        np.testing.assert_allclose(med,original.loc[(panel,h),MODELS].astype(float),rtol=1e-12)
        records.append(dict(panel=panel,h=h,**med.to_dict()))
    c=read('pass-score-v1/cells.csv')
    c=c[(c.factor==1)&(c.radius==25)&c.model.isin(MODELS)]
    sums=c.groupby(['h','model'])[['hits','ref','alerts']].sum()
    np.testing.assert_array_equal(sums.xs('shared',level=1).hits,[132,130,73,37,19,2,0])
    np.testing.assert_array_equal(sums.xs('sgp4',level=1).hits,[139,138,72,38,26,3,0])
    z=read('observed-breakup-v3/metrics.csv')
    shape=z.query('run<3 and panel=="early"').groupby(['model','family']).joint_km.mean().groupby('model').mean()
    assert abs(1-shape.transfer/shape.prior-.465)<.001
    out.mkdir(exist_ok=False)
    pd.DataFrame(records).to_csv(out/'position_and_range_km.csv',index=False)
    sums.to_csv(out/'screening25.csv')
    (out/'audit.json').write_text(json.dumps(dict(checks=counts,shape=shape.to_dict(),sources=sources),indent=2))
    print(counts,shape)
    print(pd.DataFrame(records).round(3).to_string(index=False))
if __name__=='__main__':run()
