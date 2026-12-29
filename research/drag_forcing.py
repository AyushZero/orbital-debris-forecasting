"""Fixed-geometry atmosphere diagnostic. Retrospective profiles never enter forecast arms."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from numba import njit
import torch
from research.decay_audit import cache,cohorts,BASE
from research.cloud_ident_probe import extended
from research.cloud_memory import coefficients,decode,K,R
from research.decay_kernel import rates
from research.decay_msafe import vintage


@njit(cache=True)
def daily(s,loc,log,cos,n):
    output=np.empty((len(s),n))
    w=np.zeros((0,11,3))
    for i in range(len(s)):
        if loc[i]<0 or loc[i]+n>len(log):raise ValueError('Unavailable weather')
        for k in range(n):
            output[i,k]=rates(s[i,6]*R,s[i,2],np.cos(s[i,0]),cos,log[loc[i]+k],.02,w)[0]
    return output


@njit(cache=True)
def integrate(z,frac,d,ratios):
    # Exact daily integrals of C(t) and (d-t)*C(t), including partial UTC days.
    out=np.zeros((len(z),2))
    for i in range(len(z)):
        a,b,tau=z[i]
        horizon=d[i]
        if not (tau>0 and horizon>0 and 0<=frac[i]<1 and horizon+frac[i]<=ratios.shape[1]):
            raise ValueError('Invalid time or insufficient coverage')
        old=prior=0.
        for j in range(ratios.shape[1]):
            t=min(horizon,j+1-frac[i])
            u=-np.expm1(-t/tau)
            c=b*t+(a-b)*tau*u
            m=b*t*t/2+(a-b)*tau*(t-tau*u)
            total=m+(horizon-t)*c
            y=ratios[i,j]
            if not np.isfinite(y) or y<=0:raise ValueError('Bad profile')
            out[i,0]+=y*(c-prior)
            out[i,1]+=y*(total-old)
            prior=c
            old=total
            if t>=horizon:break
    return out


def readout(s,d,integrals):
    # Identical secular map to cloud_memory.evolve with separate integrated rates.
    loss,phase=torch.from_numpy(integrals).T
    unit=s.clone()
    unit[:,7]=1
    md,wd,od,node,_,_,_,C,A,*_=coefficients(unit)
    i,O,e,w,M,n,a,b=s.T
    motion=n*(1+3*loss)
    axis=(K/motion)**(2/3)
    ecc=(e-A/C*loss).clamp_min(0)
    t=torch.from_numpy(d)*1440
    q=torch.stack((i,O+od*t+2*node/C*1440*phase,ecc,w+wd*t,
                   M+md*t+3*n*1440*phase,motion,axis,b),1)
    p,v,ok=decode(q)
    crossed=axis*(1-ecc)<=1+100/R
    return p.numpy(),(ok&~crossed&torch.isfinite(v).all(1)).numpy(),crossed.numpy()


def run(source,out):
    out.mkdir(parents=True,exist_ok=False)
    c=cache()
    rows=cohorts(c)
    def read(name):return pd.read_csv(source/(name+'.csv'),dtype={'id':str})
    f=read('prefix')
    assert np.array_equal(f.id,c.ids) and np.array_equal(f.panel=='sync',c.sync)
    z=f[['dynamic_start','dynamic_end','dynamic_tau']].to_numpy()
    env=extended()
    j,frac=env.index(rows)
    j,frac=j.numpy(),frac.numpy()
    np.testing.assert_allclose(env.days[j]+frac,f.origin/86400,rtol=0,atol=1e-9)
    assert np.array_equal(env.days[j-7],env.days[j]-7)
    s=c.s.numpy()
    args=env.cos.numpy()
    prior=daily(s,j-7,env.log.numpy(),args,7).mean(1,keepdims=True)
    with np.load('results/decay-weather-v1/weather.npz') as weather:
        assert np.array_equal(weather['tags'],[vintage(day) for day in env.days[j]])
        msafe=daily(s,weather['loc'],weather['log'],args,184)/prior
    controls={'identity':np.ones_like(msafe),'msafe':msafe,
              'projected':daily(s,c.loc.numpy()*185,c.dynamic.log.numpy(),args,184)/prior,
              'retrospective':daily(s,j,env.log.numpy(),args,184)/prior}
    data=read('rates')
    fixed=read('fixed')
    exits=read('exits').merge(f[['id','panel','row']],on=['id','panel'],validate='m:1')
    for name,ratio in controls.items():
        for (panel,h),g in fixed.groupby(['panel','h']):
            k=g.row.to_numpy()
            d=g.lead.to_numpy()
            calc=integrate(z[k],frac[k],d,ratio[k])
            p,valid,_=readout(c.s[k],d,calc)
            with np.load(BASE/f'{panel}_{h}d.npz') as b:
                assert np.array_equal(b['ids'],g.id)
                err=np.where(valid,np.linalg.norm(p-b['reference'][:,:3],axis=1),20000.)
            fixed.loc[g.index,name]=err
            fixed.loc[g.index,name+'_invalid']=(~valid).astype(int)
            if name=='identity':np.testing.assert_allclose(err,g.dynamic,atol=.001,rtol=0)
        for h,g in data.groupby('h'):
            k=g.row.to_numpy()
            d=g.days.to_numpy()
            change,phase=integrate(z[k],frac[k],d,ratio[k]).T
            data.loc[g.index,name+'_motion']=change/d
            data.loc[g.index,name+'_phase']=2*phase/d**2
            if name=='identity':
                np.testing.assert_allclose(phase*2/d**2,g.dynamic_phase,atol=1e-13)
                np.testing.assert_allclose(change/d,g.dynamic_motion,atol=1e-13)
        for h,g in exits.groupby('h'):
            k=g.row.to_numpy()
            d=c.delta[k]+h
            calc=integrate(z[k],frac[k],d,ratio[k])
            _,_,crossed=readout(c.s[k],d,calc)
            exits.loc[g.index,name]=crossed.astype(int)
            if name=='identity':assert np.array_equal(crossed,g.dynamic)
        print(name,'complete',flush=True)
    for key,table in [('rates',data),('fixed',fixed),('exits',exits)]:
        table.to_csv(out/(key+'.csv'),index=False,mode='x')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--source',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    run(**vars(cli.parse_args()))
