"""Development only. Distinguish visibility, supported physical scenarios and retrospective reconstruction."""
import json
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sgp4.api import Satrec
from research.observed_inputs import ROOT, DAY, prefixes, H, FAMILIES, event
from research.exposure_score import MAIN,SURV,read,take,phase,counts,RADII,summary

OUT=ROOT.parent/'observed-cloud-v2'
FEATURES=['age','rate','gap','height','drag','trend']

def cadence(times,width):
    # Use complete symmetric training windows at the same UTC as forecast.
    t=np.asarray(times)
    if not len(t) or max(t)>0:raise ValueError('Future observation')
    days=np.arange(np.ceil(width),15-np.ceil(width))
    return (abs(t[:,None]+days).min(0)<=width).mean()

def features(r):
    t=(np.asarray(r['times'])-r['issue'])/DAY
    if len(t)<2 or t[-1]>0 or np.any(np.diff(t)<=0):raise ValueError('Prefix chronology')
    s=[Satrec.twoline2rv(*pair) for pair in r['history']]
    a=np.array([o.a*o.radiusearthkm for o in s])
    return dict(local=cadence(t,.25),day_rate=cadence(t,1),wide_rate=cadence(t,3),age=-t[-1],rate=np.log(len(t)),gap=np.median(np.diff(t)),
                height=a[-1]*(1-s[-1].ecco)-6378.135,drag=np.arcsinh(np.median([o.bstar for o in s])*1e4),
                trend=np.arcsinh((a[0]-a[-1])/(t[-1]-t[0])*100))

def predict(train,test,y):
    if set(train.family)&set(test.family):raise ValueError('Event overlap')
    z=StandardScaler().fit(train[FEATURES])
    fit=LogisticRegression(C=.1).fit(z.transform(train[FEATURES]),y)
    return fit.predict_proba(z.transform(test[FEATURES]))[:,1]

def moments(f,p):
    if p.ndim!=2 or len(p)!=f.shape[1] or not np.all((0<=p)&(p<=1)):raise ValueError('Survival')
    members=np.einsum('por,om->prm',f,p)
    within=counts(f*f,(p*(1-p)).mean(1))
    return members.mean(2),np.sqrt(within),members.std(2)

def recover(y,x,seen,p):
    # Expanded membership known retrospectively. Positivity floor fixed before scoring.
    w=seen/np.maximum(.1,p)
    return dict(raw=counts(y,seen),ratio=counts(y,seen)/seen.mean(),ipw=np.einsum('por,o->pr',y,w),
                model=counts(x),assisted=counts(x)+np.einsum('por,o->pr',y,w)-np.einsum('por,o->pr',x,w))

def run(out=OUT):
    out.mkdir(exist_ok=True)
    if any(out.iterdir()):raise FileExistsError(out)
    df=pd.read_csv(SURV/'probabilities.csv',dtype={'id':str})
    with np.load(SURV/'conditional.npz') as z:paths=1-z['prob']
    np.testing.assert_allclose(paths.mean(1),df.joint_survival,atol=1e-9)
    df['ix']=df.index
    df=df[df.panel=='sync'].copy()
    rows=prefixes()
    feat=pd.DataFrame([dict(id=r['id'],**features(r)) for r in rows]).set_index('id')
    scores=[]; coverage=[]; forecasts=[]; calibration=[]
    for h in H:
        groups=[]
        for g in FAMILIES:
            name=f'{g}_{h}'
            a=read(MAIN/name,'shared')
            b=read(ROOT/name,'wide')
            offsets=pd.Series(json.loads((ROOT/name/'offset.json').read_text())).abs()
            d=df[(df.h==h)&(df.family==g)].set_index('id',verify_integrity=True).join(feat)
            d['offset']=offsets.reindex(d.index).where(d.index.isin(b['ids']),np.inf)
            d['seen']=d.offset<=.25
            legacy=read(MAIN/name,'target')
            assert set(legacy['ids'])==set(d.index[d.seen])
            np.testing.assert_allclose(legacy['state'],b['state'][take(b,legacy['ids'])],atol=1e-8,rtol=0)
            d['valid']=d.index.isin(a['ids'])
            keys=d.index[d.valid&d.seen]
            d.loc[keys,'coherence']=np.cos(phase(a['state'][take(a,keys)])-phase(b['state'][take(b,keys)]))
            d['tier']=np.digitize(d.trend,np.arcsinh([1,10]))
            groups.append(d)
        allrows=pd.concat(groups,verify_integrity=True)
        for g in FAMILIES:
            name=f'{g}_{h}'
            a=read(MAIN/name,'shared')
            b=read(ROOT/name,'wide')
            tr=allrows[allrows.family!=g]
            test=allrows[allrows.family==g]
            d=test[test.valid].copy()
            p=predict(tr,d,tr.seen)
            d['p']=p
            calibration.append(d.reset_index()[['id','h','family','seen','offset','p','tier','coherence','status']])
            ix=take(a,d.index)
            x=a['mixed'][:,ix]
            fixed=a['fixed'][:,ix]
            rho=d.tier.map(tr.groupby('tier').coherence.mean()).fillna(0).clip(0,1).values
            blend=x+(fixed-x)*rho[None,:,None]
            mu,ind,weather=moments(x,paths[d.ix])
            base=dict(family=g,h=h)
            coverage.append(dict(**base,issued=len(test),unsupported=len(test)-len(d),unknown=sum(test.status<0),
                tight=test.seen.sum(),legacy=len(read(MAIN/name,'target')['ids']),day=sum(test.offset<=1),
                wide=sum(test.offset<=3),missing_alive=sum((test.status==0)&(test.offset>3)),
                brier=np.mean((p-d.seen)**2),constant=np.mean((tr.seen.mean()-d.seen)**2)))
            local=d.local.to_numpy()
            forecasts.append(pd.DataFrame(dict(**base,probe=np.repeat(np.arange(len(x)),3),radius=np.tile(RADII,len(x)),
                supported=counts(x).ravel(),surviving=mu.ravel(),independent_sd=ind.ravel(),weather_sd=weather.ravel(),
                visible=counts(x,p).ravel(),recent=counts(x,d.joint_survival*local).ravel(),pooled=mu.ravel()*local.mean(),phase_blend=counts(blend).ravel())))
            def compare(task,truth,estimates):
                for method,value in estimates.items():
                    for j,r in enumerate(RADII):
                        scores.append(dict(**base,task=task,method=method,radius=r,**summary(value[:,j],truth[:,j])))
            for width in (.25,1,3):
                use=(d.offset<=width).values
                y=b['fixed'][:,take(b,d.index[use])]
                truth=counts(y)
                compare(f'phase{width}',truth,dict(fixed=counts(fixed[:,use]),mixed=counts(x[:,use]),blend=counts(blend[:,use])))
                prob=p if width==.25 else predict(tr,d,tr.offset<=width)
                rate=d[{.25:'local',1:'day_rate',3:'wide_rate'}[width]].values
                compare(f'visible{width}',truth,dict(all=counts(x),constant=counts(x)*(tr.offset<=width).mean(),
                    recent=counts(x,d.joint_survival*rate),pooled=mu*rate.mean(),cadence=counts(x,rate),selected=counts(x,prob),blend=counts(blend,prob),survival=mu))
                if width>.25:
                    train=tr[tr.offset<=width]
                    q=predict(train,d[use],train.seen)
                    compare(f'recover{width}',truth,recover(y,x[:,use],d.seen.values[use].astype(float),q))
                    if width==3:
                        rng=np.random.default_rng(404)
                        for typ,prob in [('random',np.full(len(q),.5)),('selective',np.where(d.height.values[use]<600,.2,.8))]:
                            for i in range(24):
                                mask=(rng.random(len(q))<prob).astype(float)
                                compare(typ,truth,recover(y,x[:,use],mask,prob))
    for k,v in [('coverage',coverage),('scores',scores),('forecasts',forecasts),('selection',calibration)]:
        (pd.concat(v) if isinstance(v[0],pd.DataFrame) else pd.DataFrame(v)).to_csv(out/(k+'.csv'),index=False)
    print(pd.DataFrame(coverage).to_string(index=False))
    print(pd.DataFrame(scores).query('radius==150').groupby(['task','method']).mae.mean().unstack().round(6).to_string())
if __name__=='__main__':run()


