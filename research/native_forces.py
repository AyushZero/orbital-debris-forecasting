"""Sensitivity to additional orbit-averaged forces with the TLE-native decoder."""
from research.native_ode import torch,decode,np,mean,coefficients,flow,R
from research.unified_env import bodies,zonals,MU
from research.native_history import time
from datetime import timezone


def perturb(s,d,u,pairs):
    rates=coefficients(s)
    def state(t):
        return mean(s,t,rates,flow(s,t,rates,u))
    mid=state(.5*d)
    end=state(d)
    # Gaussian quadrature in eccentric anomaly would also work here; periodic midpoint grid.
    E=(torch.arange(48,dtype=s.dtype)+.5)*np.pi/24
    i,O,e,w,M,n,a,b=mid.T[:,:,None]
    a=a*R
    g=1-e*E.cos()
    r=a*g
    cf,sf=(E.cos()-e)/g,(1-e**2).sqrt()*E.sin()/g
    cu,su=cf*w.cos()-sf*w.sin(),sf*w.cos()+cf*w.sin()
    nx=torch.stack([O.cos(),O.sin(),0*O],2)
    normal=torch.stack([O.sin()*i.sin(),-O.cos()*i.sin(),i.cos()],2)
    radial=nx*cu[:,:,None]+torch.linalg.cross(normal,nx)*su[:,:,None]
    tang=torch.linalg.cross(normal,radial)
    z=radial[:,:,2]
    prev,cur,dp,dc=1.,z,0.,1.
    A,B,C=0,0,0
    coeff=zonals()
    for l in range(2,9):
        prev,cur=cur,((2*l-1)*z*cur-(l-1)*prev)/l
        dp,dc=dc,((2*l-1)*(prev+z*dc)-(l-1)*dp)/l
        if l>=5:
            strength=coeff[l]*MU/r**2*(R/r)**l
            A+=strength*(l+1)*cur
            B-=strength*dc*tang[:,:,2]
            C-=strength*dc*normal[:,:,2]
    pos=radial*r[:,:,None]
    epochs=np.array([time(p).replace(tzinfo=timezone.utc).timestamp() for p in pairs])+43200*d.numpy()
    for body,mu in zip(bodies(epochs),(1.32712440018e11,4902.8)):
        center=torch.as_tensor(body.copy())[:,None,:]
        delta=center-pos
        dist=center.norm(dim=2,keepdim=True)
        acc=mu*(delta/delta.norm(dim=2,keepdim=True)**3-center/dist**3)
        if mu>1e10:
            along=(center*pos).sum(2)/dist[:,:,0]
            lit=(along>=0)|(r**2-along**2>R**2)
            acc-=4.56e-9*1.3*.01*lit[:,:,None]*center*149597870.7**2/dist**3
        A+=(radial*acc).sum(2)
        B+=(tang*acc).sum(2)
        C+=(normal*acc).sum(2)
    def delta(v):
        return (v*g).mean(1)*86400*d
    p=a*(1-e**2)
    h=(MU*p).sqrt()
    di=delta(r*cu*C/h)
    dn=delta(r*su*C/(i.sin().clamp(min=1e-6)*h))
    de=delta((p*sf*A+((p+r)*cf+r*e)*B)/h)
    edw=delta((-p*cf*A+(p+r)*sf*B)/h)
    angle=torch.atan2(edw,end[:,2]+de)
    end[:,0]+=di
    end[:,1]+=dn
    end[:,2]=torch.hypot(end[:,2]+de,edw)
    end[:,3]+=angle-dn*i[:,0].cos()
    end[:,4]-=angle*(1-e[:,0]**2).sqrt()+delta(2*r*A/(MU*a).sqrt())
    return decode(end)
