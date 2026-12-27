"""Paired summaries for the predeclared development ablation."""
import numpy as np
import pandas as pd
from research.attribution import OUT,save,SEEDS,event

def interval(g):
    rng=np.random.default_rng(607)
    blocks=[np.flatnonzero(g.cloud.values==name) for name in sorted(g.cloud.unique())]
    a,b=g.shared.values,g.regression.values
    diff=[]
    for _ in range(20):
        i=np.column_stack([rng.choice(block,size=(100,len(block))) for block in blocks])
        diff.extend(np.median(a[i],axis=1)-np.median(b[i],axis=1))
    return np.percentile(diff,[2.5,97.5])

def describe(g):
    x,y=g.shared,g.regression
    return dict(n=len(g),shared=x.median(),regression=y.median(),delta=x.median()-y.median(),
        wins=(x<y).sum(),ties=(x==y).sum(),paired=(x-y).median(),
        shared_mean=x.mean(),regression_mean=y.mean(),
        shared_p90=x.quantile(.9),regression_p90=y.quantile(.9),
        shared_fail=g.shared_failed.sum(),regression_fail=g.regression_failed.sum(),
        seed_wins=sum(g[f'seed{i}'].median()<y.median() for i in SEEDS),
        sgp4=g.sgp4.median(),fixed=g.fixed.median(),static=g.static.median())

def main():
    df=pd.read_csv(OUT/'paired.csv')
    df['family']=df.cloud.map(event)
    summary=[];groups=[]
    for (p,h),g in df.groupby(['panel','h']):
        lo,hi=interval(g)
        row=dict(panel=p,h=h,**describe(g),low=lo,high=hi)
        for by in ['cloud','family']:
            for key,x in g.groupby(by):
                groups.append(dict(panel=p,h=h,by=by,key=key,**describe(x)))
            m=g.groupby(by)[['shared','regression']].median()
            row[by+'_delta']=(m.shared-m.regression).mean()
        summary.append(row)
    save('summary',summary)
    save('groups',groups)
    print(pd.DataFrame(summary).round(2).to_string(index=False))
    t=pd.DataFrame(groups)
    print(t[t['by']=='cloud'].pivot(index=['panel','h'],columns='key',values='delta').round(1))
    print(t.groupby('by').delta.agg(['size',lambda x:(x<0).sum()]))
if __name__=='__main__':main()
