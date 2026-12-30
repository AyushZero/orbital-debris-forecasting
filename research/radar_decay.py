"""Retrospective incremental value of undated RCS classes, no deployment."""
import pandas as pd
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier
from research.radar_selection import OUT,BREAK,CLASSES,event

def panel():
    cat=pd.read_csv(OUT/'members.csv',dtype={'id':str})
    obs=pd.read_csv(BREAK/'observations.csv',dtype={'id':str})
    start=obs[obs.label=='120'].merge(cat[['id','rcs','cloud']],on=['id','cloud'],validate='one_to_one')
    d=start[start.rcs.isin(CLASSES)].copy()
    d['family']=d.cloud.map(event)
    d['small']=(d.rcs=='SMALL').astype(int)
    d['drag']=np.arcsinh(d.bstar*1e4)
    for h in (30,90,180):
        later=obs[obs.label==str(120+h)].set_index('id',verify_integrity=True)
        span=d.id.map(later.age)-d.age
        if not span.dropna().between(h-6.01,h+6.01).all():raise ValueError('Mismatched epoch')
        d[str(h)]=(d.a-d.id.map(later.a))*h/span
    return d

def fit(train,test,cols,task):
    if set(train.family)&set(test.family):raise ValueError('Event overlap')
    params=dict(max_iter=80,max_leaf_nodes=7,learning_rate=.06,min_samples_leaf=25,
                early_stopping=False,l2_regularization=1.,random_state=41)
    weight=1/train.groupby('family').id.transform('size')
    weight=weight/weight.mean()
    if task=='loss':
        model=HistGradientBoostingRegressor(loss='absolute_error',**params)
        model.fit(train[cols],np.arcsinh(train.y),sample_weight=weight)
        return np.sinh(model.predict(test[cols]))
    if task!='availability':raise ValueError('Unknown outcome')
    model=HistGradientBoostingClassifier(**params)
    model.fit(train[cols],train.y,sample_weight=weight)
    return model.predict_proba(test[cols])[:,1]

def run():
    d=panel()
    rows=[];predictions=[]
    for h in (30,90,180):
        for task in ('availability','loss'):
            part=d.assign(y=d[str(h)].notna().astype(int)) if task=='availability' else d.dropna(subset=[str(h)]).assign(y=lambda t:t[str(h)])
            for g in sorted(part.family.unique()):
                train=part[part.family!=g]
                test=part[part.family==g].copy()
                out=test[['id','cloud','family','rcs','y']].assign(task=task,h=h)
                for method,extra in [('geometry',[]),('class_only_added',['small']),('drag',['drag']),('drag_class',['drag','small'])]:
                    cols=['perigee','apogee','i']+extra
                    estimate=fit(train,test,cols,task)
                    out[method]=estimate
                    residual=estimate-test.y
                    err=abs(residual) if task=='loss' else residual**2
                    rows.append(dict(family=g,h=h,task=task,method=method,n=len(err),score=err.mean(),
                        small=err[test.small==1].mean(),medium=err[test.small==0].mean()))
                predictions.append(out)
    result=pd.DataFrame(rows)
    result.to_csv(OUT/'decay.csv',mode='x',index=False)
    pd.concat(predictions).to_csv(OUT/'predictions.csv',mode='x',index=False)
    print(result.pivot(index=['task','family','h'],columns='method',values='score').round(5))
if __name__=='__main__':run()
