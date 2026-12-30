"""Resolution, cohort, ranking and frozen-orbit persistence controls."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from research.exposure_score import read,take,summary,MAIN,FINE,H,FAMILIES,MODELS,KINDS
from research.cloud_exposure import mixed_exposure,RADII,counts
from research.exposure_replay import prefixes,event,sgp,valid

SCORES=Path('results/exposure-score-v1')


def conditional_rank(x,y,alt):
    # Center ranks inside altitude strata. Include ties and empty strata.
    def centered(v):
        r=np.zeros(len(v))
        for a in np.unique(alt):
            k=alt==a
            r[k]=rankdata(v[k])-(1+sum(k))/2
        return r
    a,b=centered(x),centered(y)
    scale=np.linalg.norm(a)*np.linalg.norm(b)
    return (a@b)/scale if scale else np.nan


def run(out):
    out.mkdir(exist_ok=False)
    with np.load(MAIN/'protocol.npz') as z:
        grid=z['targets']
    with np.load(FINE/'protocol.npz') as z:
        subset=z['targets']
    loc=np.array([np.flatnonzero((grid==row).all(1)).item() for row in subset])
    convergence=[]
    rows=[]
    checks=[]
    controls=[]
    raw=prefixes()
    table=pd.read_csv(SCORES/'matched.csv')
    for family in FAMILIES:
        batch=[r for r in raw if event(r['cloud'])==family]
        assert len({r['issue'] for r in batch})==1
        y=sgp([r['history'][-1] for r in batch],np.array([batch[0]['issue']]))
        assert valid(y).all()
        initial=mixed_exposure(y[0],grid)
        ids=pd.Index([r['id'] for r in batch])
        for h in H:
            tags=dict(family=family,h=h)
            folder=f'{family}_{h}'
            ref=read(MAIN/folder,'target')
            later=read(MAIN/folder,'later')
            common=ref['ids']
            for m in MODELS:
                common=common.intersection(read(MAIN/folder,m)['ids'])
            fine={}
            for model in ('target',*MODELS):
                a=read(MAIN/folder,model)
                b=read(FINE/folder,model)
                assert a['ids'].equals(b['ids'])
                idx=take(a,common)
                for kind in (('fixed',) if model=='target' else KINDS):
                    x=counts(a[kind][loc][:,idx])
                    z=counts(b[kind][:,idx])
                    fine[model+'_'+kind]=z
                    for j,r in enumerate(RADII):
                        delta=abs(x[:,j]-z[:,j])
                        convergence.append(dict(**tags,model=model,kind=kind,radius=r,
                            mean_change=delta.mean(),max_change=delta.max(),mean=z[:,j].mean()))
            for panel in ['primary','repeat','later','fine']:
                keys=common if panel in ('primary','fine') else common.intersection(later['ids'])
                ii=ids.get_indexer(keys)
                assert ii.min()>=0
                static=counts(initial[:,ii])
                g=table[(table.parent==family)&(table.h==h)&(table.panel==panel)]
                for j,r in enumerate(RADII):
                    if panel=='fine':
                        y=fine['target_fixed'][:,j]
                        alt=subset[:,0]
                        forecasts={k:v[:,j] for k,v in fine.items() if k!='target_fixed'}
                        forecasts['persistence']=static[loc,j]
                    else:
                        panel_data=g[g.radius==r].sort_values('probe')
                        y=panel_data.truth.to_numpy()
                        assert len(y)==len(grid)
                        alt=grid[:,0]
                        forecasts={m+'_'+k:panel_data[m+'_'+k].to_numpy() for m in MODELS for k in KINDS}
                        forecasts['persistence']=static[:,j]
                    for name,x in forecasts.items():
                        rows.append(dict(**tags,panel=panel,radius=r,name=name,
                            within=conditional_rank(x,y,alt),**summary(x,y)))
            # Every matched score is conditional. Unsupported cases cannot be counted as zeros.
            alt=common.intersection(later['ids'])
            a=counts(ref['fixed'][:,take(ref,alt)])
            b=counts(later['fixed'][:,take(later,alt)])
            for j,r in enumerate(RADII):
                checks.append(dict(**tags,radius=r,matched=len(alt),**summary(b[:,j],a[:,j])))
    pd.DataFrame(convergence).to_csv(out/'convergence.csv',index=False)
    pd.DataFrame(checks).to_csv(out/'reference.csv',index=False)
    df=pd.DataFrame(rows)
    df.to_csv(out/'diagnostics.csv',index=False)
    print(df.query("radius==150 and h>=90").groupby(['panel','name'])[['mae','rank','within']].mean().round(5))


if __name__=='__main__':
    run(Path('results/exposure-audit-v1'))
