"""R6 locked numeric OMM adapters. No file access to validation data."""
from functools import lru_cache
from types import SimpleNamespace
import numpy as np
import pandas as pd
import torch
from research.r6_preflight import native,shared,FOLDS
from research.cloud_memory import evolve,coefficients,R
from research.cloud_area import features,AREA
from research.cloud_atmosphere import profiles
from research.cloud_cal_score import load,gate,solve

DAY=86400000000

def prefix(sats,times):
    z=native(sats)
    s=z[-1:]
    age=(times[-1]-np.asarray(times,dtype=np.int64))/DAY
    unit=s.clone()
    unit[:,7]=1.
    response=float(coefficients(unit)[7][0])*1440
    b=np.array([v.bstar for v in sats])
    n=np.array([v.no_kozai*720/np.pi for v in sats])
    use=age>=3
    c=response*b
    trend=np.median((n[-1]-n[use])/(3*n[-1]*age[use]))
    med=np.median(c)
    bound=max(abs(c[-1]),abs(med),1e-10)
    recent=c[-1]+.25*np.clip(trend-c[-1],-abs(c[-1]),abs(c[-1]))
    a=s.new_tensor([[max(0,recent),max(0,med),np.clip(trend,0,2*bound)]])
    i,_,e,_,_,_,axis,_=s[0].tolist()
    x=s.new_tensor([[(R*(axis*(1-e)-1)-500)/250,np.cos(i),np.log1p(100*e),
        np.log(len(age)),age[1]-age[0],age[-2],
        *np.arcsinh(1e6*np.array([c[-1],med,trend,trend-c[-1],np.median(abs(c-med))]))]])
    dt=s.new_tensor(age[:-1])[None]
    motion=z[:-1,5][None]
    mask=dt>=.25
    ls=((dt*(1-motion/s[:,5,None])*mask).sum(1)/(3*(mask*dt.square()).sum(1)).clamp_min(1e-10)).clamp_min(0)
    return s,x,a,dt,motion,torch.stack([ls,ls,torch.ones_like(ls)],1),response

@lru_cache(None)
def climate(day):
    # Daily drivers are lagged, averaging 27 completed-driver profiles.
    try:
        log,drv=profiles(np.arange(day-26,day+1))
    except KeyError:
        return None
    env=SimpleNamespace(log=torch.from_numpy(np.log(np.exp(log).mean(0,keepdims=True))),
        drv=torch.from_numpy(drv.mean(0,keepdims=True)),
        cos=torch.cos((torch.arange(12,dtype=torch.double)+.5)*np.pi/12))
    return env,SimpleNamespace(log=torch.from_numpy(log[-1:]),drv=env.drv,cos=env.cos)

@lru_cache(None)
def networks(fold):
    return load(fold,[])

def atmospheric(s,dt,motion,epoch,folds):
    weather=climate(epoch//DAY)
    if weather is None:return None
    env,today=weather
    ix=(torch.zeros(1,dtype=torch.long),s.new_tensor([(epoch%DAY)/DAY]))
    tokens,mask,ctx,raw=features(s,dt,motion,today,ix)
    trend=torch.nanmedian(torch.sinh(4*tokens[:,:,2]).masked_fill(~(mask&(tokens[:,:,0]>=3/14)),torch.nan),1).values
    nominal=(ctx[:,3]*5).exp()*1e-6
    start=coefficients(s)[7]*1440
    drift=torch.where(torch.isfinite(trend),trend*nominal,start)
    recent=(start+.25*(drift-start).clamp(-start.abs(),start.abs())).clamp_min(0)
    x=(tokens,mask,ctx,raw,nominal*raw/AREA,recent)
    weight=gate(s,x,env,ix[0])
    hp=R*(s[:,6]*(1-s[:,2])-1)
    def params(net):
        area,tau,b=net(*x)
        return torch.stack([area.log(),tau.log(),b,net.density(hp,env.drv)])
    values=[torch.lerp(params(a),params(b),weight) for fold in folds for a,b in zip(*networks(fold))]
    loga,logtau,b,bias=torch.stack(values).mean(0)
    return float(weight),env,ix,(loga+bias).exp(),logtau.exp(),b

@lru_cache(None)
def transfer_data(h):
    x=pd.read_csv('results/cloud-alt-v1/detail.csv')
    x=x[(x.panel=='original')&(x.h==h)]
    w=pd.concat([pd.read_csv(f'results/cloud-alt-v1/original_{f}_controls.csv') for f in FOLDS])
    g=x.merge(w[['id','weight']],on='id',validate='1:1').sort_values(['weight','id'])
    assert len(g)==len(x)>0 and np.isfinite(g[['weight','sgp4']]).all().all()
    return g.weight.to_numpy(),g.sgp4.to_numpy()

def radius(h,weight):
    w,e=transfer_data(h)
    size=min(len(w),int(np.ceil(2*np.sqrt(len(w)))))
    j=int(np.clip(np.searchsorted(w,weight)-size//2,0,len(w)-size))
    return float(np.quantile(e[j:j+size],.8,method='higher'))

@torch.no_grad()
def predict(sats,times,targets,folds=FOLDS):
    s,x,a,dt,motion,ls,response=prefix(sats,times)
    params=shared(x,a,folds)
    atm=atmospheric(s,dt,motion,times[-1],folds)
    for h,t in targets.items():
        days=(t-times[-1])/DAY
        d=s.new_tensor([days])
        status,p,v=sats[-1].sgp4_tsince(days*1440)
        states={'sgp4':(p,status==0 and np.isfinite(v).all())}
        for name,z in [('shared',params),('least_squares',ls)]:
            pos,vel,ok=evolve(s,d,z)
            states[name]=(pos[0].numpy(),bool(ok[0]) and response>0)
        rad=None
        if atm is not None:
            weight,env,ix,area,tau,b=atm
            y=solve(s,d,env,ix,None,area,tau,b,int(np.ceil(2*days)))[0]
            states['anchored']=(y[:3],bool(y[6]))
            if np.isfinite(weight):rad=radius(h,weight)
        yield h,states,rad
