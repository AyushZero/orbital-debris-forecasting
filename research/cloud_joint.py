"""Joint effective drag estimator for the retrospective development panels.

Separate initial drag, long-term exposure and a fragment relaxation time.
The absolute density/area scale is regularized, not independently identified.
"""
import numpy as np
import torch
from torch import nn
from research.cloud_area import prepare,MEDIAN,features
from research.cloud_density import AREA,R,coefficients,Density


def consistent_prefix(s,index,x,env):
    """Post hoc sensitivity: require corroboration of an extreme long trend.

    Reject older tokens only when a km-scale axis discrepancy also exceeds
    eight times both the recent drift and the GP rate. Require two recent
    measurements. Never inspect a propagation outcome to apply this rule.
    """
    tokens,mask,ctx,_ = x
    age = tokens[:,:,0]*14
    drift = torch.sinh(tokens[:,:,1]*5)/1e5
    short = mask & (age<3)
    rate = (drift/age).abs()
    recent = torch.nanmedian(rate.masked_fill(~short,torch.nan),1).values
    bound = 8*torch.maximum(recent,3*coefficients(s)[7].abs()*1440)
    jump = drift.abs()*(2/3)*(s[:,6]*R)[:,None]
    bad = mask & ~short & (short.sum(1)[:,None]>=2) & (rate>bound[:,None]) & (jump>1.)
    if not bad.any():
        return x
    keep = mask & ~bad
    # If only the recent arc is usable, give the median estimator that arc.
    motion = (1-drift)*s[:,5,None]
    clean = features(s,age,motion.masked_fill(~keep,torch.nan),env,index,
                     allow_short=True)
    changed = bad.any(1)
    return tuple(torch.where(changed.view(-1,*([1]*(a.ndim-1))),b,a)
                 for a,b in zip(x,clean))


def prepare_joint(records,env,*,screen=False):
    s,index,x = prepare(records,env)
    if screen:
        x = consistent_prefix(s,index,x,env)
    tokens,mask,ctx,raw = x
    # Match the encoder's clean, long-baseline observations for the trend.
    ratio = torch.sinh(4*tokens[:,:,2])
    select = mask & (tokens[:,:,0]>=3/14)
    trend = torch.nanmedian(ratio.masked_fill(~select,torch.nan),1).values
    # Undo context scaling: log(C_ref*1e6)/5 at the issue geometry.
    nominal = (ctx[:,3]*5).exp()*1e-6
    epoch = coefficients(s)[7]*1440
    prior = nominal*raw/AREA
    drift = torch.where(torch.isfinite(trend),trend*nominal,epoch)
    recent = (epoch+.25*torch.clamp(drift-epoch,-epoch.abs(),epoch.abs())).clamp_min(0)
    # Disagreement is an observable input, never a future error flag.
    return s,index,(*x,prior,recent)


class SharedDensity(Density):
    def forward(self,h,drivers):
        return .20*super().forward(h,drivers)  # log multiplier in [-.4,.4]


class Joint(nn.Module):
    def __init__(self):
        super().__init__()
        self.phi = nn.Sequential(nn.Linear(4,16),nn.Tanh(),nn.Linear(16,12),nn.Tanh())
        self.head = nn.Sequential(nn.Linear(19,16),nn.Tanh(),nn.Linear(16,4))
        self.density = SharedDensity()
        self.double()
        nn.init.zeros_(self.head[-1].weight)
        nn.init.zeros_(self.head[-1].bias)

    def forward(self,tokens,mask,ctx,raw,prior,recent):
        pooled = self.phi(tokens).masked_fill(~mask[:,:,None],0).sum(1)/mask.sum(1).clamp_min(1)[:,None]
        disagreement = ((recent-prior)/(prior+1e-9)).asinh()
        gate,offset,logit,mix = self.head(torch.cat((pooled,ctx,disagreement[:,None]),1)).T
        # NASA-derived population median and likelihood, with a bounded departure
        # from the measured prefix trend. This is an effective aerodynamic area.
        shrink = .12*torch.sigmoid(gate-1.)
        log_area = torch.lerp(raw.log(),np.log(MEDIAN)*torch.ones_like(raw),shrink)+.45*offset.tanh()
        area = log_area.exp().clamp(.001,2.)
        tau = 2*torch.exp(np.log(60)*logit.sigmoid())
        start = torch.lerp(prior,recent,torch.sigmoid(mix+1.5))
        return area,tau,start


def initial_rate(s,env,index,area):
    from research.cloud_density import forcing
    return forcing(s[:,6]*R,s[:,2],s[:,0].cos(),env,index[0],area=area)[0]
