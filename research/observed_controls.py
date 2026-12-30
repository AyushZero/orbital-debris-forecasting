"""Development sensitivity to selection and calibration windows."""
import numpy as np
import pandas as pd
from research.observed_breakup import OUT,PARENTS,parents,anchor,release,impulses,scale,width,shape,distance,event

def run():
    chosen,t=parents()
    ps={g:anchor(chosen[g],t[g]) for g in PARENTS}
    data=pd.read_csv(OUT/'observations.csv')
    rows=[]
    for seed in (41,42,43):
        grid=(.11,.15,.2,.3,.4,.6,.8,1.)
        samples={lo:impulses(seed,lo) for lo in grid}
        widths={(lo,g):width(release(p,samples[lo])[:,0]) for lo in grid for g,p in ps.items()}
        for cutoff in (14,30,60):
            d=data[(data.label=='first')&(data.age<=cutoff)]
            ratios={lo:{g:width(d[d.cloud==g].a)/widths[lo,g] for g in ps} for lo in grid}
            for g,p in ps.items():
                other=[k for k in ps if event(k)!=event(g)]
                def loss(lo):
                    return np.mean([np.mean([abs(np.log(ratios[lo][k])) for k in other if event(k)==e])
                                    for e in set(event(k) for k in other)])
                best=min(grid,key=loss)
                obs=d[d.cloud==g][['a','e','i','node']].to_numpy()
                for method,lo,factor in [('prior',.11,1.),('speed',.11,scale(g,ratios[.11])),('selection',best,1.)]:
                    y=release(p,samples[lo]*factor)
                    rows.append(dict(seed=seed,cloud=g,family=event(g),cutoff=cutoff,n=len(obs),method=method,
                        lo=lo,scale=factor,km=distance(shape(obs,p,0),shape(y,p,0))))
    df=pd.DataFrame(rows)
    df.to_csv(OUT/'controls.csv',index=False,mode='x')
    print(df.groupby(['cutoff','family','method']).km.mean().unstack().round(2))
    print(df.query('cutoff==30 and method=="selection"').groupby('cloud').lo.mean())
if __name__=='__main__':run()
