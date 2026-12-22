"""Fixed-area secular Neural ODE. TEME, WGS72 mean elements, days.

Uses native_elements (Vallado et al. 2006) secular rates and periodic map.
The orbit-average uses eccentric anomaly and a tangential projection of
atmospheric rotation. No TLE drag coefficient or inferred A/m enters the RHS.
"""
import numpy as np
import torch
from torch import nn
from research.cloud_atmosphere import OUT, HEIGHTS
from research.native_elements import R,K,coefficients,decode,initial

AREA = .02
CD = 2.2
TAU = 15.  # days, common round timescale from prior development experiments


class Density(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(4,10),nn.Tanh(),nn.Linear(10,1)).double()
        nn.init.zeros_(self.net[-1].weight)
        nn.init.zeros_(self.net[-1].bias)

    def forward(self,h,drivers):
        # One function shared across all objects, no ID, event or history feature.
        f,avg,ap = drivers.T
        x = torch.stack(((h-500)/250,(f-120)/70,(avg-120)/70,
                         (ap.log1p()-2)/2),1)
        return 2*self.net(x).flatten().tanh()


class Atmosphere:
    def __init__(self):
        with np.load(OUT/"profiles.npz") as cache:
            self.log = torch.from_numpy(cache["log"])
            self.drv = torch.from_numpy(cache["drv"])
            self.days = cache["days"]
        # Half orbit suffices because only cos(E) enters.
        self.cos = torch.cos((torch.arange(12,dtype=torch.double)+.5)*np.pi/12)

    def index(self,records):
        t = np.array([r["times"][-1]/86400 for r in records])
        j = np.searchsorted(self.days,np.floor(t))
        assert np.all(self.days[j+184]==self.days[j]+184)
        return torch.from_numpy(j),torch.from_numpy(t%1)


def forcing(a,e,cosi,env,j,net=None,*,area=AREA):
    """Return positive -0.5*dlog(a)/day and approximate -de/day.

    vis-viva energy loss averaged with dM=(1-e*cos(E))*dE. Approximate
    eccentricity damping by the first cosine moment of the energy loss.
    """
    u = e[:,None]*env.cos
    h = a[:,None]*(1-u)-R
    grid = ((h-100)/25).clamp(0,len(HEIGHTS)-1)
    k = grid.long().clamp_max(len(HEIGHTS)-2)
    profile = env.log[j]
    rho = torch.lerp(profile.gather(1,k),profile.gather(1,k+1),grid-k).exp()
    if net is not None:
        # A perigee-conditioned multiplier on the entire orbit average.
        rho = rho*net(a*(1-e)-R,env.drv[j]).exp()[:,None]
    v = (398600.8/a).sqrt()*1000
    rot = 7.292115e-5*a*1000*cosi/v
    angular = rot*(1-e.square()).sqrt()
    speed = (((1+u)/(1-u)-2*angular[:,None]+(rot[:,None]*(1-u)).square()).clamp_min(0)).sqrt()
    power = rho*speed*(1+u-angular[:,None]*(1-u))
    factor = CD*area*v*86400
    return .5*factor*power.mean(1),factor*(power*env.cos).mean(1).clamp_min(0)


def integrate(s,d,env,index,net=None,*,steps=12,mode="memory",observed=False,area=AREA,
              tau=TAU,initial_drag=None):
    """Exponential midpoint for relaxation, midpoint for log-axis, e and angles."""
    i,O,e,w,M,n,axis,_ = s.T
    zero = torch.zeros_like(n)
    # Remove all B* terms. Update J2-dominated precession with a and p.
    md,wd,od,*_ = coefficients(torch.cat((s[:,:7],zero[:,None]),1))
    a0 = axis*R
    p0 = a0*(1-e.square())
    a = a0
    j,frac = index
    dt = d/steps
    ci = i.cos()
    C,D = forcing(a,e,ci,env,j,net,area=area)
    if initial_drag is not None:
        # Retain the initial orbit-averaged ratio of eccentricity to energy loss.
        D = D*(initial_drag/C.clamp_min(1e-20))
        C = initial_drag
    valid = (a*(1-e)>R+100)
    if mode not in ("frozen","instant","memory"):
        raise ValueError(mode)
    for k in range(steps):
        mid_a = a*torch.exp(-dt*C)
        mid_e = (e-.5*dt*D).clamp_min(0)
        valid = valid & (mid_a*(1-mid_e)>R+100)
        mid_a = mid_a.clamp_min(R+100)
        if mode!="frozen":
            day = j+(frac+dt*(k+.5)).floor().long() if observed else j
            c,b = forcing(mid_a,mid_e,ci,env,day,net,area=area)
            if mode=="memory":
                blend = -torch.expm1(-dt/tau)
                avg = 1-blend*tau/dt
                cm,dm = torch.lerp(C,c,avg),torch.lerp(D,b,avg)
                C,D = torch.lerp(C,c,blend),torch.lerp(D,b,blend)
            else:
                C,D = c,b
                cm,dm = c,b
        else:
            cm,dm = C,D
        a = (a*torch.exp(-2*dt*cm)).clamp_min(R+100)
        e = (e-dt*dm).clamp_min(0)
        valid = valid & (a*(1-e)>R+100)
        ratio = (a0/mid_a)**1.5
        scale = ratio*(p0/(mid_a*(1-mid_e.square()))).square()
        M = M+1440*dt*(n*ratio+(md-n)*scale)
        O = O+1440*dt*od*scale
        w = w+1440*dt*wd*scale
    motion = K/(a/R)**1.5
    return torch.stack((i,O,e,w,M,motion,a/R,zero),1),valid


def forecast(*args,**kwargs):
    q,valid = integrate(*args,**kwargs)
    p,v,ok = decode(q)
    return np.column_stack((p,v,valid&ok&torch.isfinite(v).all(1),q[:,5]))
