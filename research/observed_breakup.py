"""Historical catalogue-conditioned breakup shapes. No yield or mass inference.

Approximate UTC anchors:
https://celestrak.org/events/asat.php
https://ntrs.nasa.gov/citations/20090017680
https://www.eusst.eu/newsroom/news/eu-sst-confirms-fragmentation-space-object-cosmos-1408
"""
import json
from datetime import datetime
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sgp4.api import Satrec
from research.observed_inputs import ROOT,PARENTS,DAY,event
from research.cloud_area import length,mixture
from research.cloud_exposure import MU,R
from research.pass_replay import sgp

OUT=ROOT.parent/'observed-breakup-v3'
UTC=dict(fengyun='2007-01-11T22:26:10',cosmos1408='2021-11-15T02:47:00',
         cosmos2251='2009-02-10T16:56:00',iridium='2009-02-10T16:56:00')
DAYS=(30,60,120,150,210,300)

def parents():
    archive=json.loads((ROOT/'parents.json').read_text())
    t={g:datetime.fromisoformat(s+'+00:00').timestamp() for g,s in UTC.items()}
    chosen={}
    for g,v in archive.items():
        ts=max(float(x) for x in v if float(x)<t[g]-60)
        pair=v[str(ts)]
        assert pair[0][2:7]==PARENTS[g] and 0<t[g]-ts<2*DAY
        chosen[g]=(ts,pair)
    # Refine around the published minute with only pre-event states.
    pair=['iridium','cosmos2251']
    clock=t[pair[0]]+np.arange(-60000,60001)/1000
    r=sgp([chosen[g][1] for g in pair],clock)[:,:,:3]
    miss=np.linalg.norm(r[:,0]-r[:,1],axis=1)
    for g in pair:t[g]=clock[miss.argmin()]
    print('2009 offset seconds, km',(miss.argmin()-60000)/1000,miss.min())
    return chosen,t

def anchor(item,t):
    ts,pair=item
    s=Satrec.twoline2rv(*pair)
    if s.sgp4_tsince((t-ts)/60)[0]:raise ValueError('Parent propagation')
    # SGP4 singly averaged mean elements, kept consistent with GP summaries.
    E=s.mm
    for _ in range(8):E-= (E-s.em*np.sin(E)-s.mm)/(1-s.em*np.cos(E))
    nu=np.arctan2(np.sqrt(1-s.em**2)*np.sin(E),np.cos(E)-s.em)
    u=s.om+nu
    c,b=np.cos(s.Om),np.sin(s.Om)
    p=np.array([c,b,0])
    q=np.array([-b*np.cos(s.im),c*np.cos(s.im),np.sin(s.im)])
    radial=p*np.cos(u)+q*np.sin(u)
    along=q*np.cos(u)-p*np.sin(u)
    a=s.am*R
    l=a*(1-s.em**2)
    r=l/(1+s.em*np.cos(nu))*radial
    v=np.sqrt(MU/l)*(s.em*np.sin(nu)*radial+(1+s.em*np.cos(nu))*along)
    return r,v,a,s.em,s.im,s.Om

def impulses(seed,lo,n=24000):
    rng=np.random.default_rng(seed)
    L=length(rng.random(n),lo)
    w,a,b,c,d=mixture(L)
    mode=rng.random(n)<w
    logam=rng.normal(np.where(mode,a,c),np.where(mode,b,d))
    unit=rng.normal(size=(n,3))
    unit/=np.linalg.norm(unit,axis=1)[:,None]
    return unit*10**rng.normal(.9*logam+2.9,.4)[:,None]/1000

def release(parent,dv):
    r,v=parent[:2]
    v=v+dv
    h=np.cross(r,v)
    a=1/(2/np.linalg.norm(r)-np.sum(v*v,axis=1)/MU)
    e=np.linalg.norm(np.cross(v,h)/MU-r/np.linalg.norm(r),axis=1)
    i=np.arctan2(np.linalg.norm(h[:,:2],axis=1),h[:,2])
    node=np.arctan2(h[:,0],-h[:,1])
    return np.column_stack((a,e,i,node))[(a>0)&(e<1)&(a*(1-e)>R+100)]

def elements(pair):
    s=Satrec.twoline2rv(*pair)
    return s.a*R,s.ecco,s.inclo,s.nodeo,s.bstar

def observations(times):
    records=[]
    for k,r in json.loads((ROOT/'sample.json').read_text()).items():
        g=r['cloud']
        for label,(t,pair) in r['pairs'].items():
            a,e,i,node,bstar=elements(pair)
            age=(t-times[g])/DAY
            if age<=0:raise ValueError('Pre-event fragment')
            records.append(dict(id=k,cloud=g,label=label,age=age,a=a,e=e,i=i,node=node,bstar=bstar,
                perigee=a*(1-e)-R,apogee=a*(1+e)-R,period=2*np.pi*np.sqrt(a**3/MU)/60))
    return pd.DataFrame(records)

def width(x):
    return np.diff(np.percentile(x,[25,75]))[0]

def rate(x):
    a,e,i=x[:,:3].T
    return -1.5*.001082616*np.sqrt(MU/a**3)*(R/(a*(1-e*e)))**2*np.cos(i)*DAY

def shape(x,parent,age):
    a,e,i,node=x.T
    center=np.array(parent[2:])[None,:]
    plane=node-center[0,3]+rate(x)*age-rate(center)[0]*age
    return np.column_stack((a,e,np.degrees(i),a*(1-e)-R,a*(1+e)-R,
                             np.degrees(np.angle(np.exp(1j*plane)))))

def distance(x,y):
    # Mean absolute quantile error in km for joint perigee/apogee projections.
    angle=np.arange(12)*np.pi/12
    basis=np.stack([np.cos(angle),np.sin(angle)])
    q=np.linspace(.02,.98,49)
    return abs(np.quantile(x[:,3:5]@basis,q,axis=0)-np.quantile(y[:,3:5]@basis,q,axis=0)).mean()

def scale(g,ratios):
    by_event={}
    for k,r in ratios.items():
        if event(k)!=event(g):by_event.setdefault(event(k),[]).append(np.log(r))
    if len(by_event)!=2:raise ValueError('Incomplete training')
    return np.exp(np.mean([np.mean(v) for v in by_event.values()]))

def run(out=OUT):
    out.mkdir(exist_ok=False)
    chosen,t=parents()
    data=observations(t)
    data.to_csv(out/'observations.csv',index=False)
    first=data[data.label=='first']
    print(first.groupby('cloud').age.describe().round(1))
    rows=[]; checks=[]; drift=[]; scatter=[]
    for g in PARENTS:
        base=data[(data.cloud==g)&(data.label=='30')].set_index('id')
        for day in DAYS[1:]:
            later=data[(data.cloud==g)&(data.label==str(day))].set_index('id')
            x=base.join(later,rsuffix='_end',how='inner')
            loss=x.a-x.a_end
            drift.append(dict(cloud=g,day=day,start=len(base),matched=len(x),total=len(later),
                median_loss=loss.median(),loss90=loss.quantile(.9),bstar_rank=spearmanr(x.bstar,loss).statistic,
                low=loss[x.bstar<=x.bstar.quantile(.25)].median(),high=loss[x.bstar>=x.bstar.quantile(.75)].median()))
    for run,(seed,lo,offset) in enumerate([(s,.11,0) for s in (41,42,43)]+[(41,.2,0),(41,.11,-60),(41,.11,60)]):
        ps={g:anchor(chosen[g],t[g]+offset) for g in PARENTS}
        impulses0=impulses(seed,lo)
        ratios={}
        for g,parent in ps.items():
            prior=release(parent,impulses0)
            early=first[(first.cloud==g)&(first.age<=30)]
            ratios[g]=width(early.a)/width(prior[:,0])
            checks.append(dict(run=run,cloud=g,age_hours=(t[g]-chosen[g][0])/3600,anchor=t[g]+offset,
                a=parent[2],e=parent[3],inc=np.degrees(parent[4]),early=len(early),ratio=ratios[g]))
        for g,parent in ps.items():
            cohort=first[first.cloud==g]
            panels={'early':cohort[cohort.age<=30],'late':cohort[cohort.age>30]}
            panels.update({str(day):data[(data.cloud==g)&(data.label==str(day))] for day in DAYS})
            for model,factor in [('prior',1.),('transfer',scale(g,ratios))]:
                sim=release(parent,impulses0*factor)
                if run==0:
                    a,e=sim[:2500,:2].T
                    scatter.append(pd.DataFrame(dict(cloud=g,model=model,period=2*np.pi*np.sqrt(a**3/MU)/60,
                        perigee=a*(1-e)-R,apogee=a*(1+e)-R)))
                for label,d in panels.items():
                    if run>=3 and label not in ('early','120'):continue
                    # Compare centered observed node residuals at each actual GP age.
                    obs=d[['a','e','i','node']].to_numpy(copy=True)
                    obs[:,3]-=rate(np.array(parent[2:])[None,:])[0]*d.age.to_numpy()
                    x=shape(obs,parent,0.)
                    ages=np.quantile(d.age,(np.arange(len(sim))+.5)/len(sim))
                    y=shape(sim,parent,np.random.default_rng(seed).permutation(ages))
                    row=dict(run=run,seed=seed,minimum=lo,seconds=offset,cloud=g,family=event(g),
                        model=model,scale=factor,panel=label,n=len(x),retained=len(sim)/len(impulses0),
                        joint_km=distance(x,y),shift=np.median(x[:,0])-parent[2])
                    for j,key in enumerate(('a','e','inc','perigee','apogee','node')):
                        row[key+'_obs']=width(x[:,j])
                        row[key+'_sim']=width(y[:,j])
                        row[key+'_err']=abs(np.log(width(y[:,j])/width(x[:,j])))
                    rows.append(row)
    for k,v in [('metrics',rows),('parents',checks),('drift',drift),('gabbard',pd.concat(scatter))]:
        pd.DataFrame(v).to_csv(out/(k+'.csv'),index=False)
    print(pd.DataFrame(rows).query('run==0 and panel=="early"')[['cloud','model','scale','n','joint_km','a_obs','a_sim','inc_err','e_err','node_err']].round(3).to_string(index=False))
if __name__=='__main__':run()


