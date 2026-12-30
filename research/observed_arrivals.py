"""Exploratory delayed-catalogue-entry transfer. No physical creation after breakup."""
import json
import numpy as np
import pandas as pd
from research.observed_inputs import ROOT,DAY,event
from research.observed_members import OUT,H,FAMILIES,read,counts,summary,RADII,take

def run():
    sample=json.loads((ROOT/'sample.json').read_text())
    issued=pd.read_csv(OUT/'probes-v2.csv')
    records=[]; metrics=[]; paths=[]
    for h in H:
        batch={}
        for g in FAMILIES:
            b=read(OUT/f'{g}_{h}','all')
            ages={k:(v['pairs']['first'][0]-v['start'])/DAY for k,v in sample.items() if event(v['cloud'])==g}
            recent=[k for k,t in ages.items() if 90<t<=120]
            late=[k for k in b['ids'] if ages[k]>120]
            with np.load(OUT/f'{g}_{h}'/'forecast.npz') as f:
                keep=np.isin(f['ids'],recent)
                if not keep.any():raise ValueError('No template')
                template=counts(f['mixed'][:,keep])/sum(keep)
            batch[g]=(len(recent),len(late),template,counts(b['fixed'][:,take(b,late)]),counts(b['fixed']))
        for g,(n,actual,template,arrival,y) in batch.items():
            factors=np.array([a/r for k,(r,a,*_) in batch.items() if k!=g])
            assert len(factors)==2
            records.append(dict(family=g,h=h,recent=n,late=actual,linear=n*h/30,transfer=n*factors.mean(),
                              low=n*factors.min(),high=n*factors.max()))
            for model,mode in [('sgp4','plain'),('shared','centered')]:
                f=issued[(issued.model==model)&(issued['mode']==mode)&(issued.family==g)&(issued.h==h)]
                x=f.extended.to_numpy().reshape(y.shape)
                np.testing.assert_allclose(f.reference.to_numpy().reshape(y.shape),y,atol=1e-12)
                paths.append(pd.DataFrame(dict(family=g,h=h,model=model,probe=f.probe.values,radius=f.radius.values,
                    none=x.ravel(),low=(x+n*template*factors.min()).ravel(),high=(x+n*template*factors.max()).ravel())))
                for method,value in [('none',0),('linear',n*h/30),('transfer',n*factors.mean()),('oracle_count',actual)]:
                    for j,r in enumerate(RADII):
                        change=value*template[:,j]
                        metrics.append(dict(family=g,h=h,radius=r,method=method,model=model,
                            arrival_mae=abs(change-arrival[:,j]).mean(),**summary(x[:,j]+change,y[:,j])))
    for name,frame in [('arrivals',pd.DataFrame(records)),('arrivals_scores',pd.DataFrame(metrics)),('arrival_paths',pd.concat(paths))]:
        frame.to_csv(OUT/(name+'.csv'),index=False,mode='x')
    print(pd.DataFrame(records).round(1).to_string(index=False))
    print(pd.DataFrame(metrics).query('radius==150').groupby(['model','family','method']).mae.mean().unstack())
if __name__=='__main__':run()

