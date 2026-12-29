"""Paired development statistics. Within-panel uncertainty only."""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd

MODELS=['shared','sgp4','regression','latest']


def bootstrap(x,y,rng):
    # Fragment-level bootstrap of difference of medians on paired predictions.
    diffs=[]
    for i in range(20):
        k=rng.integers(len(x),size=(50,len(x)))
        diffs.extend(np.median(x[k],1)-np.median(y[k],1))
    return np.quantile(diffs,[.025,.975])


def run(source,out):
    out.mkdir(parents=True,exist_ok=False)
    rng=np.random.default_rng(287)
    old=pd.read_csv('results/decay-audit-v3/objects.csv',dtype={'id':str})
    summaries=[]
    coverage=[]
    cases=[]
    for h in [30,90,180]:
        for panel in ['original','sync']:
            d=pd.read_csv(source/f'{panel}_{h}.csv',dtype={'id':str})
            allrows=old[(old.h==h)&(old.panel==panel)]
            assert not d.duplicated(['id','policy']).any()
            for cloud,group in allrows.groupby('cloud'):
                miss=group[~group.matched]
                coverage.append(dict(h=h,panel=panel,cloud=cloud,total=len(group),missing=len(miss),
                    earlier_missing=(miss.status==1).sum(),later_missing=(miss.status==0).sum(),
                    unknown_missing=(miss.status<0).sum()))
                fixed=d[(d.cloud==cloud)&(d.policy=='fixed')].set_index('id')
                assert set(fixed.index)==set(group[group.matched].id)
                for policy,g in d[d.cloud==cloud].groupby('policy'):
                    q=g.set_index('id').loc[fixed.index]
                    assert np.array_equal(q.target,fixed.target)
                    assert (q.lead>0).all() and (q.latest_lead>0).all()
                    assert (q.latest_lead<=q.lead+1e-9).all()
                    assert np.allclose(q.loc[q.updates==0,MODELS[:3]],fixed.loc[q.updates==0,MODELS[:3]])
                    row=dict(h=h,panel=panel,cloud=cloud,policy=policy,n=len(q),
                        refreshed=int((q.updates>0).sum()),median_updates=q.updates.median(),
                        median_lead=q.lead.median(),p90_lead=q.lead.quantile(.9),
                        latest_extra=int((q.latest_lead<q.lead).sum()))
                    for m in MODELS:
                        x=q[m].to_numpy()
                        assert np.isfinite(x).all()
                        row[m+'_median']=np.median(x)
                        row[m+'_p90']=np.quantile(x,.9)
                        row[m+'_invalid']=q[m+'_invalid'].sum()
                        row[m+'_angle']=q[m+'_angle'].abs().median()
                        row[m+'_wins_fixed']=(q[m]<fixed[m]).mean()
                        row[m+'_above_penalty']=(x>20000).sum()
                        for key in q.index[x>20000]:
                            cases.append(dict(id=key,model=m,km=q.loc[key,m],h=h,panel=panel,policy=policy,cloud=cloud))
                        if m!='shared':
                            row['beats_'+m]=(q.shared<q[m]).mean()
                            row['paired_delta_'+m]=np.median(q.shared-q[m])
                            if m=='sgp4' or (cloud=='cosmos1408' and h==180):
                                row[m+'_lo'],row[m+'_hi']=bootstrap(q.shared.to_numpy(),x,rng)
                    summaries.append(row)
    s=pd.DataFrame(summaries)
    s.to_csv(out/'scores.csv',index=False,mode='x')
    pd.DataFrame(coverage).to_csv(out/'coverage.csv',index=False,mode='x')
    pd.DataFrame(cases).to_csv(out/'extremes.csv',index=False,mode='x')
    primary=s.query("h==180 and cloud=='cosmos1408' and policy=='weekly'")
    gates=dict(medians=bool((primary.shared_median<primary.sgp4_median).all()),
               tails=bool((primary.shared_p90<=primary.sgp4_p90).all()),
               invalid=bool((primary.shared_invalid<=primary.sgp4_invalid).all()))
    assert len(primary)==2
    (out/'gates.json').write_text(json.dumps(gates,indent=2))
    print(gates)
    print(s.query("cloud=='cosmos1408' and h==180")[['panel','policy','n','refreshed','median_lead',
          'shared_median','sgp4_median','regression_median','latest_median','shared_p90','sgp4_p90',
          'beats_sgp4','sgp4_lo','sgp4_hi']].round(3).to_string(index=False))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--source',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    run(**vars(cli.parse_args()))
