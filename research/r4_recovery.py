"""Independent Cartesian breakup generator and frozen mean-element inversion."""
import numpy as np
import pandas as pd
import torch
from numba import njit
from research.cloud_area_synthetic import draw
from research.cloud_area import features,MEDIAN
from research.cloud_density import R,K,AREA
from research.cloud_ident_score import exposure
from research.r3_score import restore,ROOT

OUT=ROOT.parent/'r4-v1'
MU=398600.8

@njit
def rhs(t,y,table,coefficient):
    x,b,z,v,w,u=y
    r=np.sqrt(x*x+b*b+z*z)
    g=-MU/r**3
    h=max(0.,min(39.999,(r-R-100)/25))
    k=int(h)
    day=t/86400
    profile=table[min(14,int(day))]
    rho=np.exp(profile[k]+(h-k)*(profile[k+1]-profile[k]))
    # Spatial structure plus a transient missing in the inversion.
    rho*=np.exp(.18*z/r+.28*np.exp(-((day-7)/1.3)**2))
    vx,vy=v+7.292115e-5*b,w-7.292115e-5*x
    drag=-500*rho*coefficient*np.sqrt(vx*vx+vy*vy+u*u)
    return np.array([v,w,u,g*x+drag*vx,g*b+drag*vy,g*z+drag*u])

@njit
def propagate(y,times,table,coefficient,step):
    t=0.
    result=np.zeros((len(times),3))
    for i,end in enumerate(times):
        while t<end:
            dt=min(step,end-t)
            a=rhs(t,y,table,coefficient)
            b=rhs(t+dt/2,y+a*dt/2,table,coefficient)
            c=rhs(t+dt/2,y+b*dt/2,table,coefficient)
            d=rhs(t+dt,y+c*dt,table,coefficient)
            y=y+dt*(a+2*b+2*c+d)/6
            t+=dt
            if np.sqrt(y[:3]@y[:3])<R+120:return result,False
        r,v=y[:3],y[3:]
        axis=1/(2/np.sqrt(r@r)-v@v/MU)
        mom=np.cross(r,v)
        result[i,0]=60*np.sqrt(MU/axis**3)
        result[i,1]=np.sqrt(max(0.,1-mom@mom/(axis*MU)))
        result[i,2]=np.arccos(mom[2]/np.sqrt(mom@mom))
    return result,True

def release(rng,n):
    size,area=draw(rng,n)
    mass=np.pi*(size/2)**2/area
    dv=rng.normal(size=(n,3))
    dv-=np.average(dv,axis=0,weights=mass)
    dv*=.01/np.sqrt(np.average((dv**2).sum(1),weights=mass))
    assert np.linalg.norm(mass@dv)<1e-9
    return area,mass,dv

def infer(s,index,x,env,nets):
    a=exposure(s,index,x,env,None)
    tok,mask,ctx,raw,prior,recent=x
    ctx=ctx.clone()
    ctx[:,4]+=(a/raw).log()/3
    values=torch.stack([m(tok,mask,ctx,a,prior*a/raw,recent)[0] for m in nets])
    return a.numpy(),values.log().mean(0).exp().numpy()

@torch.no_grad()
def main():
    from research.cloud_ident_probe import extended
    env=extended()
    torch.set_num_threads(1)
    nets=restore('cosmos1408','decay')
    day=int(np.datetime64('2021-12-15').astype(int))
    j=np.searchsorted(env.days,day)
    assert np.all(env.days[j-14:j+1]==np.arange(day-14,day+1))
    table=env.log[j-14:j+1].numpy().copy()
    output=[]
    for alt in (450,650,850):
        # Paired fragments, observation times and noise across perturbations.
        for factor in (.65,1.,1.6):
            rng=np.random.default_rng(404)
            n=64
            truth,mass,dv=release(rng,n)
            speed=np.sqrt(MU/(R+alt))
            inc=np.deg2rad(82)
            cases=[]
            for i in range(n):
                cd=rng.uniform(1.9,2.5)
                y=np.r_[R+alt,0.,0.,dv[i]+[0.,speed*np.cos(inc),speed*np.sin(inc)]]
                times=np.r_[0.,np.sort(rng.uniform(.5,13.5,7)),14.]*86400
                noise=rng.normal(0,1e-6,len(times))
                fine,valid=propagate(y,times,table,truth[i]*factor*cd,10.)
                coarse,valid2=propagate(y,times,table,truth[i]*factor*cd,20.)
                row=dict(alt=alt,factor=factor,id=i,area=truth[i],mass=mass[i],cd=cd,valid=valid,
                    flip=valid!=valid2,step_ppm=abs(coarse[-1,0]/fine[-1,0]-1)*1e6 if valid and valid2 else np.nan)
                output.append(row)
                if valid:cases.append((row,fine,times,noise))
            # Independent noisy proxy for the shared scale, with 10% log scatter.
            anchor=factor*np.exp(rng.normal(0,.1))
            s=torch.zeros((len(cases),8),dtype=torch.double)
            t=torch.tensor(np.stack([z[2] for z in cases]))
            age=14-t[:,:-1]/86400
            last=torch.tensor(np.stack([z[1][-1] for z in cases]))
            s[:,2]=last[:,1]
            s[:,0]=last[:,2]
            ix=(torch.full((len(cases),),int(j)),torch.zeros(len(cases),dtype=torch.double))
            for noisy in (False,True):
                motions=torch.tensor(np.stack([f[:,0]*(1+eps*noisy) for _,f,_,eps in cases]))
                s[:,5]=motions[:,-1]
                s[:,6]=(K/s[:,5])**(2/3)
                tok,mask,ctx,raw=features(s,age,motions[:,:-1],env,ix)
                prior=(ctx[:,3]*5).exp()*1e-6*raw/AREA
                # No synthetic B-star truth. Use historical drift as the recent proxy.
                x=(tok,mask,ctx,raw,prior,prior)
                direct,learned=infer(s,ix,x,env,nets)
                for i,(row,*_) in enumerate(cases):
                    suffix='' if noisy else '_clean'
                    row.update({key+suffix:val for key,val in dict(direct=direct[i],learned=learned[i],
                        anchored=learned[i]/anchor,prior=MEDIAN,anchor=anchor).items()})
    pd.DataFrame(output).to_csv(OUT/'synthetic.csv',index=False,mode='x')
if __name__=='__main__':main()
