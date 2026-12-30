"""Add recent GP-only objects to an issued forecast without reference selection."""
import numpy as np
import pandas as pd
from research.observed_members import OUT,H,FAMILIES,counts,summary,read,RADII
from research.exposure_score import MAIN,SURV

def extend(issued,primary,secondary,survival=None):
    issued=set(issued)
    ids=pd.Index(primary['ids'])
    gp=pd.Index(secondary['ids'])
    if not ids.is_unique or not gp.is_unique or not set(ids)<=issued:raise ValueError('Membership')
    if len(ids)!=primary['mixed'].shape[1] or len(gp)!=secondary['mixed'].shape[1]:
        raise ValueError('Alignment')
    keep=~gp.isin(issued)
    x=counts(primary['mixed'],survival)
    extra=counts(secondary['mixed'][:,keep]) if keep.any() else np.zeros_like(x)
    return x,x+extra,sorted(issued-set(ids))

def run():
    df=pd.read_csv(SURV/'probabilities.csv',dtype={'id':str})
    rows=[]; values=[]
    for h in H:
        for g in FAMILIES:
            name=f'{g}_{h}'
            d=df[(df.panel=='sync')&(df.h==h)&(df.family==g)].set_index('id',verify_integrity=True)
            with np.load(OUT/name/'forecast.npz') as f:
                gp=dict(ids=f['ids'],mixed=f['mixed'])
                assert np.array_equal(np.isin(gp['ids'],d.index),f['status']=='issued')
            b=read(OUT/name,'all')
            y=counts(b['fixed'])
            for model in ('sgp4','shared','regression'):
                a=read(MAIN/name,model)
                for mode in ('plain','survival','centered'):
                    prob=None if mode=='plain' else d.loc[a['ids'],'joint_survival'].values
                    if mode=='centered':prob=1-d.loc[a['ids'],'centered'].values
                    x,z,missing=extend(d.index,a,gp,prob)
                    for method,est in [('issued',x),('extended',z)]:
                        for j,r in enumerate(RADII):
                            rows.append(dict(family=g,h=h,model=model,mode=mode,radius=r,method=method,
                                             unsupported=len(missing),**summary(est[:,j],y[:,j])))
                    values.append(pd.DataFrame(dict(family=g,h=h,model=model,mode=mode,
                        probe=np.repeat(np.arange(len(x)),3),radius=np.tile(RADII,len(x)),
                        issued=x.ravel(),extended=z.ravel(),reference=y.ravel())))
    pd.concat(values).to_csv(OUT/'probes-v2.csv',index=False,mode='x')
    s=pd.DataFrame(rows)
    s.to_csv(OUT/'hybrid-v2.csv',index=False,mode='x')
    print(s.query('radius==150').groupby(['mode','model','method']).mae.mean().unstack())
    print(s.query('radius==150 and model=="shared"').groupby(['family','mode','method']).mae.mean().unstack())
if __name__=='__main__':run()

