"""Fragment-specific effective area with fixed atmospheric density.

NASA Standard Breakup Model satellite branch (>11 cm), collision cumulative
length exponent and Gaussian mixture in log10(m²/kg), Stansbery et al., pp. 2-3:
https://amostech.com/TechnicalPapers/2008/Orbital_Debris/Stansbery.pdf
Length truncation, numerical integration and estimator bounds are study choices.
"""
import numpy as np
from scipy.special import ndtr
import torch
from torch import nn
from research.cloud_density import AREA,R,initial,forcing
from research.cloud_memory_train import BASE

OUT = BASE.parent/"cloud-area-v1"


def length(u,lo=.11,hi=2.):
    if not .11<=lo<hi:
        raise ValueError("Expected spacecraft fragments in the large-object branch")
    return (lo**-1.71+np.asarray(u)*(hi**-1.71-lo**-1.71))**(-1/1.71)


def mixture(L):
    if np.any(np.asarray(L)<.11):
        raise ValueError("Outside large spacecraft branch")
    z = np.log10(L)
    return (np.clip(.3+.4*(z+1.2),0,1),
            np.clip(-.6-.318*(z+1.1),-.95,-.6),
            np.clip(.1+.2*(z+1.3),.1,.3),
            np.clip(-1.2-1.333*(z+.7),-2,-1.2),
            np.clip(.5-(z+.5),.3,.5))


def prior(lo=.11,hi=2.):
    # Midpoint quadrature over the latent length CDF, no modern RCS labels.
    w,m,s,n,t = mixture(length((np.arange(512)+.5)/512,lo,hi))
    x = np.linspace(-5,2,1401)
    z,u = (x[:,None]-m)/s,(x[:,None]-n)/t
    cdf = (w*ndtr(z)+(1-w)*ndtr(u)).mean(1)
    pdf = (w*np.exp(-.5*z*z)/s+(1-w)*np.exp(-.5*u*u)/t).mean(1)/np.sqrt(2*np.pi)
    quantiles = 10**np.interp([.05,.5,.95],cdf,x)
    return quantiles,torch.from_numpy(-np.log(pdf))


QUANTILES,NLL = prior()
MEDIAN = float(QUANTILES[1])


def penalty(area):
    k = ((area.log10()+5)*200).clamp(0,len(NLL)-1)
    i = k.long().clamp_max(len(NLL)-2)
    return torch.lerp(NLL[i],NLL[i+1],k-i)


def features(s,age,motion,env,index,*,allow_short=False):
    """Each token describes a historical observation relative to the last GP.
    Inputs: age in days (NaN padding), un-Kozai mean motions in radians/min.
    """
    j,_ = index
    c,_ = forcing(s[:,6]*R,s[:,2],s[:,0].cos(),env,j)
    mask = (age>=.25)&torch.isfinite(motion)
    dt = torch.where(mask,age,torch.ones_like(age))
    drift = torch.where(mask,1-motion/s[:,5,None],torch.zeros_like(dt))
    # dn/n ~ 3 C dt. Retain signed evidence until the physical readout.
    ratio = drift/(3*dt*c[:,None].clamp_min(1e-14))
    eligible = mask&(age>=3)
    if allow_short:
        eligible = torch.where(eligible.any(1)[:,None],eligible,mask)
    raw = (AREA*torch.nanmedian(ratio.masked_fill(~eligible,torch.nan),1).values)
    raw = torch.where(raw>0,raw,raw.new_tensor(MEDIAN)).clamp(.001,2.)
    hp = R*(s[:,6]*(1-s[:,2])-1)
    tokens = torch.stack((dt/14,(drift*1e5).asinh()/5,ratio.asinh()/4,
                          (ratio*AREA/raw[:,None]-1).asinh()/3),2)
    ctx = torch.stack(((hp-500)/250,torch.log1p(100*s[:,2]),s[:,0].cos(),
                       (c*1e6).log()/5,(raw/MEDIAN).log()/3,mask.sum(1).clamp_min(1).log()/4),1)
    return tokens,mask,ctx,raw


def prepare(records,env):
    histories = [r["history"] for r in records]
    s = initial([h[-1] for h in histories])
    index = env.index(records)
    pairs = [p for h in histories for p in h[:-1]]
    use = [p[0][9:14]==h[-1][0][9:14] and float(p[1][52:63])>6.5
           for h in histories for p in h[:-1]]
    motion = s.new_full((len(pairs),),torch.nan)
    motion[use] = initial([p for p,ok in zip(pairs,use) if ok])[:,5]
    age = s.new_full((len(s),max(map(len,histories))-1),torch.nan)
    n = torch.zeros_like(age)
    start = 0
    for k,r in enumerate(records):
        times = np.asarray(r["times"])
        if len(times)!=len(histories[k]) or np.any(np.diff(times)<=0) or not 7*86400<=times[-1]-times[0]<=14.001*86400:
            raise ValueError("Invalid prefix")
        size = len(times)-1
        age[k,:size] = torch.from_numpy((times[-1]-times[:-1])/86400)
        n[k,:size] = motion[start:start+size]
        start += size
    return s,index,features(s,age,n,env,index)


class Encoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.phi = nn.Sequential(nn.Linear(4,16),nn.Tanh(),nn.Linear(16,12),nn.Tanh())
        self.read = nn.Sequential(nn.Linear(18,16),nn.Tanh(),nn.Linear(16,2))
        self.double()
        nn.init.zeros_(self.read[-1].weight)
        nn.init.zeros_(self.read[-1].bias)

    def forward(self,tokens,mask,ctx,raw):
        pooled = self.phi(tokens).masked_fill(~mask[:,:,None],0.).sum(1)/mask.sum(1).clamp_min(1)[:,None]
        gate,offset = self.read(torch.cat((pooled,ctx),1)).T
        weight = torch.sigmoid(2+gate)
        log_ratio = weight*(raw/MEDIAN).log()+1.5*offset.tanh()
        return (MEDIAN*log_ratio.exp()).clamp(.001,2.)
