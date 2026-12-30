"""Audit coverage, transfer and forced class-specific drag models."""
import numpy as np
import pandas as pd
from research.radar_selection import OUT,CLASSES
from research.radar_decay import panel,fit

def run():
    def read(name):return pd.read_csv(OUT/(name+'.csv'))
    a=read('members')
    assert a.id.is_unique and len(a)==5896 and a.age.count()==5651
    assert read('tira').total.sum()==299 and read('tira').below11.sum()==183
    assert read('eiscat').residual.tolist()==[0,0,60,0,100,0,0]
    b=read('breakup')
    assert len(b)==432 and b.km.isna().equals(b.n<30)
    table=b.query('period=="later"').pivot(index=['seed','cutoff','cloud','rcs'],columns='model',values='km')
    print('later contrasts improved',sum(table.original<table.prior),len(table))
    p=read('predictions')
    assert not p.duplicated(['task','id','h']).any()
    assert np.isfinite(p[['drag','drag_class','geometry','class_only_added']]).all().all()
    d=panel()
    assert len(p[p.task=='availability'])==3*len(d)
    for task in ('loss','availability'):
        q=p[p.task==task]
        print(task,len(q),'changed',sum(abs(q.drag-q.drag_class)>1e-10))
        s=q.assign(error=abs(q.drag-q.y)**(1 if task=='loss' else 2))
        np.testing.assert_allclose(s.groupby(['family','h']).error.mean(),read('decay').query(
            'task==@task and method=="drag"').sort_values(['family','h']).score)
    rows=[]
    for h in (30,90,180):
        obs=d.dropna(subset=[str(h)]).assign(y=lambda t:t[str(h)])
        for g in sorted(obs.family.unique()):
            for k in CLASSES:
                train=obs[(obs.family!=g)&(obs.rcs==k)]
                test=obs[(obs.family==g)&(obs.rcs==k)]
                assert len(set(train.family))==2
                x=fit(train,test,['perigee','apogee','i','drag'],'loss')
                ref=p[(p.task=='loss')&(p.h==h)].set_index('id').loc[test.id.astype(int)]
                np.testing.assert_allclose(ref.y,test.y)
                rows.append(dict(h=h,family=g,rcs=k,n=len(x),forced=abs(x-test.y).sum(),
                    pooled=abs(ref.drag-ref.y).sum()))
    scores=pd.DataFrame(rows)
    scores.to_csv(OUT/'forced.csv',mode='x',index=False)
    s=scores.groupby(['family','h']).sum(numeric_only=True)
    print(s[['forced','pooled']].div(s.n,axis=0).round(4))
if __name__=='__main__':run()

