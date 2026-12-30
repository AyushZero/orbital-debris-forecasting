"""Verify an inference-only replay. Summarize missing support and ranking sensitivity."""
from pathlib import Path
import numpy as np
import pandas as pd
from research.exposure_forecast import forecast
from research.exposure_replay import MODELS,FAMILIES,H
from research.exposure_score import MAIN,SURV
from research.exposure_audit import SCORES

OUT=Path('results/exposure-verify-v1')


def verify():
    OUT.mkdir(exist_ok=False)
    checks=[]
    source=pd.read_csv(SURV/'probabilities.csv',dtype={'id':str})
    with np.load(SURV/'conditional.npz') as archive:
        weights=1-archive['prob']
    saved=pd.read_csv(SCORES/'forecasts.csv',float_precision='round_trip')
    saved=saved[saved.kind=='mixed']
    for family in FAMILIES:
        for h in H:
            cohort=source[(source.panel=='sync')&(source.family==family)&(source.h==h)]
            for m in MODELS:
                with np.load(MAIN/f'{family}_{h}'/(m+'.npz')) as data:
                    ids=data['ids']
                    ix=cohort.set_index('id').index.get_indexer(ids)
                    assert (ix>=0).all() and len(ids)==len(cohort)
                    probability=weights[cohort.index[ix]]
                    inputs=dict(ids=ids,states=data['state'],valid=data['ok'],survival=probability)
                    if family=='cosmos1408' and h==180 and m=='shared':
                        np.savez_compressed(OUT/'example.npz',**inputs)
                    x=forecast(**inputs)
                d=saved[(saved.family==family)&(saved.h==h)&(saved.model==m)].sort_values(['probe','radius'])
                residuals=[]
                for key,v in [('plain',x['geometric_count']),('joint',x['weighted_count']),
                              ('min_path',x['scenario_count'].min(2)),('max_path',x['scenario_count'].max(2))]:
                    residuals.append(abs(d[key].to_numpy()-v.ravel()).max())
                assert max(residuals)<1e-10
                stats=x['scenario_count'][:,1].mean(0)
                checks.append(dict(family=family,h=h,model=m,issued=len(ids),invalid=len(x['excluded']),
                    unsupported_mass=x['excluded_survival_mass'].mean(),max_difference=max(residuals),
                    geometry150=x['geometric_count'][:,1].mean(),weighted150=stats.mean(),
                    low150=stats.min(),high150=stats.max()))
    pd.DataFrame(checks).to_csv(OUT/'checks.csv',index=False)
    print(pd.DataFrame(checks).query("model=='shared'").round(6).to_string(index=False))
    d=pd.read_csv('results/exposure-audit-v1/diagnostics.csv')
    d['segment']=np.where(d.h==30,'30','90+180')
    d.groupby(['panel','radius','segment','name'])[['mae','rmse','rank','within','ratio']].mean().to_csv(OUT/'summary.csv')
    # Fine results must be compared with identical coarse probes, not all 192.
    a=pd.read_csv(SCORES/'matched.csv')
    a=a[(a.family==a.parent)&(a.panel=='primary')&a.probe.isin(np.arange(48)*4+np.arange(48)%4)]
    fine=d[d.panel=='fine'].copy()
    fine=fine[fine.name!='persistence']
    comparison=[]
    for r in fine.itertuples():
        q=a[(a.family==r.family)&(a.h==r.h)&(a.radius==r.radius)]
        assert len(q)==48
        comparison.append(dict(family=r.family,h=r.h,radius=r.radius,name=r.name,
                   coarse=abs(q[r.name]-q.truth).mean(),fine=r.mae))
    check=pd.DataFrame(comparison)
    check.to_csv(OUT/'resolution.csv',index=False)
    print('maximum mean error change',abs(check.coarse-check.fine).max())


if __name__=='__main__':
    verify()
