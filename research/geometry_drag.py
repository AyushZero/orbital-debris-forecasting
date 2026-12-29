"""Experimental uninterrupted GP propagation with geometry-dependent drag.

All lengths in km internally, elapsed times in days. The base C is the
prefix-fitted effective secular rate. The density quadrature supplies ratios,
not an estimate of a physical area or independently measured density.
"""
import numpy as np
from numba import njit
import torch
from research.decay_kernel import rates,R
from research.cloud_memory import coefficients,decode


@njit(cache=True)
def derivative(y,t,a0,e0,ci,z,profile,cos,weights,base_c,base_d,denom,feedback):
    # y = log(a0/a), eccentricity, integral(n/n0-1), integral(precession scale-1)
    a=a0*np.exp(-y[0])
    e=max(0.,y[1])
    if a*(1-e)<=R+100:
        raise ArithmeticError('RK stage outside orbit domain')
    c,b=base_c,base_d
    if feedback:
        c,b=rates(a,e,ci,cos,profile,.02,weights)
    scale=(z[1]+(z[0]-z[1])*np.exp(-t/z[2]))/denom
    freq=np.exp(1.5*y[0])
    precession=freq*(a0*(1-e0**2)/(a*(1-e**2)))**2
    return np.array([2*c*scale,-b*scale if e>0 else 0.,freq-1.,precession-1.])


@njit(cache=True)
def trial(y,t,dt,a0,e0,ci,z,profile,cos,weights,c,b,denom,feedback):
    args=(a0,e0,ci,z,profile,cos,weights,c,b,denom,feedback)
    k1=derivative(y,t,*args)
    stage=y+.5*dt*k1
    if unsafe(y,stage,a0):return y,False
    k2=derivative(stage,t+.5*dt,*args)
    stage=y+.5*dt*k2
    if unsafe(y,stage,a0):return y,False
    k3=derivative(stage,t+.5*dt,*args)
    stage=y+dt*k3
    if unsafe(y,stage,a0):return y,False
    k4=derivative(stage,t+dt,*args)
    v=y+(dt/6)*(k1+2*k2+2*k3+k4)
    v[1]=max(0.,v[1])
    if not np.isfinite(v).all():raise ArithmeticError('Nonfinite integrated state')
    return v,not unsafe(y,v,a0)


@njit(cache=True)
def unsafe(y,stage,a0):
    # Retry steps passing the proxy boundary or moving over half a 25 km
    # atmosphere bin in either radius or radial eccentricity amplitude.
    return (a0*np.exp(-stage[0])*(1-max(0.,stage[1]))<=R+100 or
            a0*max(stage[0]-y[0],y[1]-max(0.,stage[1]))>12.5)


@njit(cache=True)
def advance(y,t,dt,a0,e0,ci,z,profile,cos,weights,c,b,denom,feedback):
    stop=t+dt
    while t<stop:
        h=stop-t
        while True:
            v,ok=trial(y,t,h,a0,e0,ci,z,profile,cos,weights,c,b,denom,feedback)
            if ok:break
            if h<1e-10 and a0*np.exp(-y[0])*(1-y[1])<=R+100.1:
                return np.full(4,np.nan)
            if t+h==t or h<1e-13:
                raise ArithmeticError('Unresolved step away from proxy boundary',t,a0*np.exp(-y[0])*(1-y[1])-R,denom)
            h*=.5
        t+=h
        y=v
    return y


@njit(cache=True)
def _integrate(state,z,days,frac,starts,logs,cos,prior,feedback,weather,substeps):
    # One uniform UTC grid per prefix. Dense queries take an independent partial
    # step. They never change the trajectory used at subsequent query epochs.
    out=np.full((len(z),days.shape[1],4),np.nan)
    w=np.empty((0,11,3))
    for i in range(len(z)):
        a0=state[i,6]*R
        e0=state[i,2]
        ci=np.cos(state[i,0])
        y=np.array([0.,e0,0.,0.])
        t=0.
        q=0
        for day in range(logs.shape[0]-starts[i]):
            if q==days.shape[1] or not np.isfinite(y[0]) or a0*np.exp(-y[0])*(1-y[1])<=R+100:break
            profile=logs[starts[i]+day]
            c,b=rates(a0,e0,ci,cos,profile,.02,w)
            denom=prior[i] if weather else c
            if not denom>0:raise ArithmeticError('No reference forcing')
            for j in range(1,substeps+1):
                end=day+j/substeps-frac[i]
                if end<=t:continue
                while q<days.shape[1] and days[i,q]<=end:
                    u=advance(y,t,days[i,q]-t,a0,e0,ci,z[i],profile,cos,w,c,b,denom,feedback)
                    if a0*np.exp(-u[0])*(1-u[1])>R+100:
                        out[i,q]=u
                    q+=1
                if q==days.shape[1]:break
                y=advance(y,t,end-t,a0,e0,ci,z[i],profile,cos,w,c,b,denom,feedback)
                t=end
                if not np.isfinite(y[0]) or a0*np.exp(-y[0])*(1-y[1])<=R+100:break
    return out


def integrate(state,z,days,frac,starts,logs,cos,prior,*,feedback=True,weather=False,substeps=2):
    """Return secular increments at each query. NaN denotes crossing the 100 km proxy."""
    n=len(state)
    if (state.shape!=(n,8) or z.shape!=(n,3) or days.ndim!=2 or days.shape[0]!=n
        or not days.shape[1] or logs.ndim!=2 or logs.shape[1]<2 or cos.ndim!=1 or not len(cos)
        or any(v.shape!=(n,) for v in (frac,starts,prior)) or not np.issubdtype(starts.dtype,np.integer)
        or not isinstance(substeps,int) or substeps<1):
        raise ValueError('Inconsistent integrator inputs')
    if (not all(np.isfinite(v).all() for v in (state,z,days,frac,cos,prior,logs))
        or np.any(days<=0) or np.any(np.diff(days,axis=1)<0) or np.any(z[:,:2]<0)
        or np.any(z[:,2]<=0) or np.any(prior<=0) or np.any((frac<0)|(frac>=1))
        or np.any(starts<0) or np.any(frac+days[:,-1]>len(logs)-starts)
        or np.any((state[:,2]<0)|(state[:,2]>=1)) or np.any(state[:,6]<=0)):
        raise ValueError('Invalid state, weather or query clock')
    return _integrate(state,z,days,frac,starts,logs,cos,prior,feedback,weather,substeps)


def readout(s,d,inc):
    """Mean elements at a query, then the existing native TEME map."""
    y=torch.from_numpy(inc)
    t=torch.as_tensor(d,dtype=torch.double)*1440
    md,wd,od,*_=coefficients(s)
    i,O,e,w,M,n,a,b=s.T
    extra,drift=1440*y[:,2],1440*y[:,3]
    arg=w+wd*(t+drift)
    anomaly=M+md*t+n*extra+(md-n)*drift
    motion=n*torch.exp(1.5*y[:,0])
    q=torch.stack((i,O+od*(t+drift),y[:,1],arg,anomaly,motion,a*torch.exp(-y[:,0]),b),1)
    p,v,ok=decode(q)
    good=ok&torch.isfinite(p).all(1)&torch.isfinite(v).all(1)&torch.isfinite(y).all(1)
    return q,p,v,good
