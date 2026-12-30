"""Post-score tracking evidence only. Never feed these labels into a forecast."""
import pandas as pd
import numpy as np
from research.observed_inputs import histories,DAY,prefixes
from research.observed_cloud import OUT,SURV

def run():
    rows=prefixes()
    bounds=[dict(r,issue=r['issue']+d*DAY) for r in rows for d in (44,35)]
    tracks,_=histories({'followup':bounds},True)
    cuts={r['id']:r['issue'] for r in rows}
    df=pd.read_csv(SURV/'probabilities.csv',dtype={'id':str})
    df=df[df.panel=='sync'].copy()
    assert len(df)==9936
    df['later']=[sum(1<(t-cuts[k])/DAY-h<=30 for t in tracks.get(k,([],{}))[0]) for k,h in zip(df.id,df.h)]
    df['revised']=df.status
    df.loc[(df.later>=2)&(df.status<0),'revised']=0
    df.loc[(df.later>=2)&(df.status==1),'revised']=-1
    df[['id','family','h','status','later','revised']].to_csv(OUT/'followup.csv',index=False,mode='x')
    print(pd.crosstab(df.status,df.revised))
    scores=[]
    for label in ('status','revised'):
        for (g,h),d in df.groupby(['family','h']):
            y=d[label].values
            ok=y>=0
            for method,p in [('joint',1-d.joint_survival),('centered',d.centered),('no_exit',np.zeros(len(d)))]:
                scores.append(dict(label=label,family=g,h=h,method=method,known=sum(ok),unknown=sum(~ok),
                    brier=np.mean((np.asarray(p)[ok]-y[ok])**2),predicted=sum(p),minimum=sum(y==1),maximum=sum(y!=0)))
    s=pd.DataFrame(scores)
    print(s.groupby(['label','family','method']).brier.mean().unstack())
    s.to_csv(OUT/'followup_scores.csv',index=False,mode='x')
if __name__=='__main__':run()
