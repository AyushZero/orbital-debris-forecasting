"""Adaptive shrinkage toward observed drag. No SGP4 in inference."""
import json
from pathlib import Path
import numpy as np
from research.coupled_ode import encode,prepare,dynamics,torch,nn,tensor,R
from research.unified_env import MU,DAY

ROOT=Path("results/adaptive-v1")


def area_proxy(s,flux):
    """Effective Cd A/m in m^2/kg under an exponential reference atmosphere.
    Normalize by orbit-mean power loss, including relative speed and time weighting.
    """
    i,O,e,w,M,n,c,a=s[:,:8].T
    E=torch.arange(48,dtype=s.dtype,device=s.device)*np.pi/24
    g=1-e[:,None]*E.cos()
    r=a[:,None]*g
    vt=(MU*a*(1-e.square())).sqrt()[:,None]/r
    vr=(MU/a).sqrt()[:,None]*e[:,None]*E.sin()/g
    relative=vt-7.292115e-5*r*i.cos()[:,None]
    H=(45+12*(flux-1)).clamp(32,70)
    density=7e-11*((250+R-r)/H[:,None]+.8*(flux[:,None]-1)).exp()
    work=.5*(g*density*(vr.square()+relative.square()).sqrt()*(vr.square()+vt*relative)).mean(1)*1000
    loss=2*MU*c.clamp(min=0)/(3*a*n*DAY)
    return loss/work.clamp(min=1.e-18)


def features(x,s):
    area=area_proxy(s,x[:,12])
    return torch.cat((x,torch.stack([(area*100).asinh(),(s[:,2]*s[:,7]/50).log1p()],1)),1)


class Adaptive(nn.Module):
    def __init__(self):
        super().__init__()
        self.head=nn.Sequential(nn.Linear(33,24),nn.Tanh(),nn.Linear(24,7))
        self.gate=nn.Sequential(nn.Linear(33,12),nn.Tanh(),nn.Linear(12,3),nn.Sigmoid())
        nn.init.zeros_(self.head[-1].weight)
        nn.init.zeros_(self.head[-1].bias)
        self.double()

    def forward(self,x):
        h=self.head(x)
        a,b,c=self.gate(x).unbind(1)
        scales=torch.stack([a,b,c,c,c,a,a],1)
        return h*scales


@torch.no_grad()
def controls(x,s,fit):
    z=((features(x,s)-tensor(fit["mu"]))/tensor(fit["sd"])).clamp(-4,4)
    net=Adaptive()
    out=[]
    for params in fit["nets"]:
        net.load_state_dict({k:tensor(v) for k,v in params.items()})
        out.append(net(z))
    return torch.stack(out).median(0).values


def forecast(pairs,days):
    rows=[]
    for d in days:
        x,s=encode(pairs,d)
        if not 155<=s[7]*(1-s[2])-R<300:
            raise ValueError("Expected initial perigee from 155 to below 300 km")
        rows.append(dict(x=x,state=s,pair=pairs[-1]))
    x,_,s=prepare(rows,[pairs]*len(rows))
    return dynamics(s,controls(x,s,json.loads((ROOT/"model.json").read_text()))).tolist()


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("--days",type=float,nargs="+",default=[1,3,7])
    args=parser.parse_args()
    print(json.dumps(dict(days=args.days,teme_km=forecast(json.loads(args.history.read_text()),args.days)),allow_nan=False))
