"""Exact solution of a neural relaxation ODE for near-Earth mean elements.

The secular coefficients and TEME map are from native_elements (Vallado et al.,
AIAA 2006-6753). This is a first-order drag model, not a density or A/m retrieval.
No forecast-time external propagator, future weather or target-derived inputs.
"""
import numpy as np
import torch
from torch import nn
from research.native_elements import initial, coefficients, decode, K, R


def inputs(records):
    s = initial([r["history"][-1] for r in records])
    unit = s.clone()
    unit[:,7] = 1.
    rates = coefficients(unit)
    response = rates[7]*1440  # C per day per unit B*
    if not (response>0).all():
        raise ValueError("Expected a positive near-Earth drag response")
    features,anchors = [],[]
    for j,r in enumerate(records):
        t = np.asarray(r["times"])
        age = (t[-1]-t)/86400
        if len(t)!=len(r["history"]) or np.any(np.diff(t)<=0) or not 7<=age[0]<=14.001:
            raise ValueError("Expected a chronological 7-14 day prefix")
        b = np.array([float(l[53:59])*10**(int(l[59:61])-5) for l,_ in r["history"]])
        n = np.array([float(l[52:63]) for _,l in r["history"]])
        use = age>=3
        c = float(response[j])*b
        trend = np.median((n[-1]-n[use])/(3*n[-1]*age[use]))
        med = np.median(c)
        recent = c[-1]+.25*np.clip(trend-c[-1],-abs(c[-1]),abs(c[-1]))
        # Limit noisy trend to the observed scale, including when B* is negative.
        bound = max(abs(c[-1]),abs(med),1e-10)
        anchors.append([max(0,recent),max(0,med),np.clip(trend,0,2*bound)])
        i,_,e,_,_,_,a,_ = s[j].tolist()
        features.append([(R*(a*(1-e)-1)-500)/250,np.cos(i),np.log1p(100*e),
                         np.log(len(t)),age[1]-age[0],age[-2],
                         *np.arcsinh(1e6*np.array([c[-1],med,trend,trend-c[-1],
                                                   np.median(abs(c-med))]))])
    return s,s.new_tensor(features),s.new_tensor(anchors)


class Memory(nn.Module):
    def __init__(self,mode):
        super().__init__()
        if mode not in ("static","shared","adaptive"):
            raise ValueError(mode)
        self.mode = mode
        self.net = nn.Sequential(nn.Linear(11,12),nn.Tanh(),nn.Linear(12,3)).double()
        self.global_tau = nn.Parameter(torch.tensor(0.,dtype=torch.double))
        nn.init.zeros_(self.net[-1].weight)
        nn.init.zeros_(self.net[-1].bias)

    def forward(self,x,anchors):
        a,b,c = self.net(x).T
        recent,median,trend = anchors.T
        start = recent*(1+.25*a.tanh())
        end = torch.lerp(median,trend,b.sigmoid())
        if self.mode=="static":
            end = start
        logit = c if self.mode=="adaptive" else self.global_tau.expand_as(c)
        tau = 2*torch.exp(np.log(60)*logit.sigmoid())  # 2 to 120 days
        return torch.stack((start,end,tau),1)


def moments(params,d):
    """C'=(C_inf-C)/tau. Return integral C and integral (d-t)*C in days."""
    start,end,tau = params.T
    z = d/tau
    rise = -torch.expm1(-z)
    return end*d+(start-end)*tau*rise, end*d.square()/2+(start-end)*tau.square()*(z-rise)


def evolve(s,d,params):
    """dn/dt=3*n0*C(t), dM/dt=mdot0+1440*(n-n0), n in radians/minute."""
    unit = s.clone()
    unit[:,7] = 1
    md,wd,od,node,_,_,_,C,A,*_ = coefficients(unit)
    i,O,e,w,M,n,a,b = s.T
    loss,phase = moments(params,d)
    motion = n*(1+3*loss)
    axis = (K/motion)**(2/3)
    ecc = (e-A/C*loss).clamp_min(0)
    t = d*1440
    q = torch.stack((i,O+od*t+2*node/C*1440*phase,ecc,w+wd*t,
                     M+md*t+3*n*1440*phase,motion,axis,b),1)
    p,v,ok = decode(q)
    return p,v,ok & (axis*(1-ecc)>1+100/R) & torch.isfinite(v).all(1)


def event(cloud):
    return "both2009" if cloud in ("iridium","cosmos2251") else cloud
