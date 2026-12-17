"""Double precision full-force RK4 with a discrete adjoint for the pilot.
Complex-step partials use the real trajectory's shadow and interpolation branches.
The original PyTorch implementation remains the reference.
"""
import numpy as np
from numba import njit
import torch
from debris.model import R,MU,J2,AU,FORCES,elements,cartesian
from debris.environment import sample

@njit(cache=True)
def rate(t,y,area,extra,env,net,feature):
    bodies,profiles,flux,kp,start=env
    learned,w,b,out,bias=net
    p,f,g,h,k,L=y
    c,s=np.cos(L),np.sin(L)
    w0=1+f*c+g*s
    q=1+h*h+k*k
    ax,ay,az=(1+h*h-k*k)/q,2*h*k/q,-2*k/q
    bx,by,bz=ay,(1-h*h+k*k)/q,2*h/q
    scale=np.sqrt(p/MU)
    d0=p/w0
    x,y1,z=d0*(c*ax+s*bx),d0*(c*ay+s*by),d0*(c*az+s*bz)
    speed=np.sqrt(MU/p)
    u,v,j=speed*(-(s+g)*ax+(c+f)*bx),speed*(-(s+g)*ay+(c+f)*by),speed*(-(s+g)*az+(c+f)*bz)
    d=np.sqrt(x*x+y1*y1+z*z)
    rx,ry,rz=x/d,y1/d,z/d
    nx,ny,nz=y1*j-z*v,z*u-x*j,x*v-y1*u
    nn=np.sqrt(nx*nx+ny*ny+nz*nz)
    nx,ny,nz=nx/nn,ny/nn,nz/nn
    a=1.5*J2*MU*R*R/d**4
    term=a*(5*rz*rz-1)
    X,Y,Z=term*rx,term*ry,term*rz-2*a*rz
    hour=int(t//3600)
    frac=t/3600-hour
    for m in range(2):
        idx=3*m
        xx=bodies[hour,idx]+frac*(bodies[hour+1,idx]-bodies[hour,idx])
        yy=bodies[hour,idx+1]+frac*(bodies[hour+1,idx+1]-bodies[hour,idx+1])
        zz=bodies[hour,idx+2]+frac*(bodies[hour+1,idx+2]-bodies[hour,idx+2])
        dx,dy,dz=xx-x,yy-y1,zz-z
        dist=np.sqrt(dx*dx+dy*dy+dz*dz)
        dr=dist**3
        body=np.sqrt(xx*xx+yy*yy+zz*zz)
        mu=1.32712440018e20 if m==0 else 4.90487e12
        X+=mu*(dx/dr-xx/body**3)
        Y+=mu*(dy/dr-yy/body**3)
        Z+=mu*(dz/dr-zz/body**3)
        along=(x*xx+y1*yy+z*zz)/body
        if m==0 and (along.real>=0 or (d*d-along*along).real>R**2):
            fac=4.56e-6*1.3*area*AU**2/dr
            X-=fac*dx
            Y-=fac*dy
            Z-=fac*dz
    day=min(int((t+start)//86400),len(profiles)-1)
    slot=min(int((t+start)//10800)+1,len(kp)-1)
    alt=(d-R)/1000
    height=(alt-100)/50
    if height.real<0:
        height=height*0
    if height.real>profiles.shape[1]-1:
        height=height*0+profiles.shape[1]-1
    lo=min(int(height.real),profiles.shape[1]-2)
    log_rho=profiles[day,lo]+(height-lo)*(profiles[day,lo+1]-profiles[day,lo])
    corr=extra
    if learned:
        x0,x1,x2,x3=(alt-600)/400,(flux[day]-120)/80,kp[slot]/9,kp[slot-1]/9
        feature[0],feature[1],feature[2],feature[3]=x0.real,x1,x2,x3
        val=bias+extra*0.
        for n in range(len(b)):
            val+=out[n]*np.tanh(b[n]+x0*w[n,0]+x1*w[n,1]+x2*w[n,2]+x3*w[n,3])
        corr+=2*np.tanh(val)
    U,V=u+7.292115e-5*y1,v-7.292115e-5*x
    drag=.5*2.2*area*np.exp(log_rho)*np.exp(corr)*np.sqrt(U*U+V*V+j*j)
    X-=drag*U
    Y-=drag*V
    Z-=drag*j
    A=X*rx+Y*ry+Z*rz
    B=X*(ny*rz-nz*ry)+Y*(nz*rx-nx*rz)+Z*(nx*ry-ny*rx)
    C=X*nx+Y*ny+Z*nz
    drift=(h*s-k*c)*C/w0
    tilt=q*C/(2*w0)
    return np.array((scale*2*p*B/w0,
        scale*(A*s+((w0+1)*c+f)*B/w0-g*drift),
        scale*(-A*c+((w0+1)*s+g)*B/w0+f*drift),
        scale*tilt*c,scale*tilt*s,w0*w0/(p*scale)+scale*drift))


@njit(cache=True)
def integrate(y,start,end,step,area,env,net,record):
    n=int(np.ceil((end-start)/step))
    tape=np.empty((4*n if record else 1,6))
    feat=np.zeros(4)
    for i in range(n):
        t=start+i*step
        dt=min(step,end-t)
        a=rate(t,y,area,0.,env,net,feat)
        y2=y+dt*a/2
        b=rate(t+dt/2,y2,area,0.,env,net,feat)
        y3=y+dt*b/2
        c=rate(t+dt/2,y3,area,0.,env,net,feat)
        y4=y+dt*c
        d=rate(t+dt,y4,area,0.,env,net,feat)
        if record:
            tape[4*i]=y
            tape[4*i+1]=y2
            tape[4*i+2]=y3
            tape[4*i+3]=y4
        y=y+dt/6*(a+2*b+2*c+d)
        radius=y[0]/(1+y[1]*np.cos(y[5])+y[2]*np.sin(y[5]))
        if not R+120000<radius<=R+2100000:
            raise ArithmeticError("outside altitude domain or divergent state")
    return y,tape


@njit(cache=True)
def backward(tape,end,step,area,env,net,lam):
    eps=1e-24
    da=0.
    feats=np.zeros((len(tape),4))
    dg=np.zeros(len(tape))
    for i in range(len(tape)//4-1,-1,-1):
        t=i*step
        dt=min(step,end-t)
        incoming=lam.copy()
        prev=np.zeros(6)
        for stage in range(3,-1,-1):
            index=4*i+stage
            factor=1./6 if stage==0 or stage==3 else 1./3
            ti=t+(dt if stage==3 else 0. if stage==0 else dt/2)
            adj=dt*(factor*incoming+prev*(1. if stage==2 else .5))
            z=tape[index].astype(np.complex128)
            for m in range(8 if net[0] else 7):
                if m<6:
                    z[m]+=1j*eps
                derivative=rate(ti,z,area+(1j*eps if m==6 else 0j),
                                1j*eps if m==7 else 0j,env,net,feats[index])
                val=0.
                for j in range(6):
                    val+=adj[j]*derivative[j].imag/eps
                if m<6:
                    z[m]-=1j*eps
                    prev[m]=val
                elif m==6:
                    da+=val
                else:
                    dg[index]=val
            lam=lam+prev
    return da,feats,dg


def inputs(net,env):
    if net.forces!=FORCES:
        raise ValueError("Compiled experiment requires full force model")
    a,b=net.density[0],net.density[2]
    weights=(net.variant in ("density","joint"),a.weight.detach().numpy(),a.bias.detach().numpy(),
             b.weight.detach().numpy()[0],b.bias.item())
    return (*[x.numpy() for x in env[:4]],float(env[4])),weights


def gradients(net,row,target,features,env,step):
    dt=target[0]-row[0]
    area,offset=net.area(features)
    args=inputs(net,env)
    initial=elements(torch.tensor(row[1:7])).numpy()
    y,tape=integrate(initial,0.,dt,step,area.item(),*args,True)
    last=torch.tensor(y,requires_grad=True)
    err=(cartesian(last)[:3]-torch.tensor(target[1:4]))/1000
    loss=torch.log1p(err.square().sum())
    grad=torch.autograd.grad(loss,last)[0].numpy()
    da,feats,dg=backward(tape,dt,step,area.item(),*args,grad)
    feat=sample(env,0,torch.tensor((np.linalg.norm(row[1:4])-R)/1000,dtype=torch.float64))[3]
    penalty=.01*(offset.square()+net.correction(feat).square())
    surrogate=da*area+penalty
    if args[1][0]:
        surrogate=surrogate+net.correction(torch.from_numpy(feats))@torch.from_numpy(dg)
    surrogate.backward()
    return loss.item()+penalty.item()


def propagate(net,x,env,area,targets,step,start=0.):
    args=inputs(net,env)
    y=elements(x).numpy()
    for end in targets:
        if end<start:
            raise ValueError("unordered target")
        y,_=integrate(y,float(start),float(end),step,float(area),*args,False)
        start=end
        yield cartesian(torch.from_numpy(y))

