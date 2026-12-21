"""Joint initial motion, time-dependent drag and short-arc reliability features."""
from collections import Counter
from functools import lru_cache
import numpy as np
import torch
from torch import nn
from research.cartesian_inventory import ROOT,OLD,read,lock,DAY
from research.dynamic_history import encode,profile
from research.dynamic_fit import Continuous,pack,positions,distance,load_model,FAIL
from research.arc_robust import screen


def enrich(z):
    r=screen(z)
    s,v,c,rate,axis,speed=z["base"]
    t,b=np.array(r["t"]),np.array(r["res"])
    A=np.column_stack((np.ones(len(t)),t,t*t))
    extra=[]
    for tau in (2.,5.,14.):
        wt=np.exp(t/tau)
        # Resolve phase offset, drift and curvature together. Shrink noisy local fits.
        prior=np.array([0.,v,c])
        ridge=np.array([1.,.05,.1])
        w=np.linalg.solve(A.T@(wt[:,None]*A)+np.diag(ridge),A.T@(wt*b)+ridge*prior)
        delta=b-A@w
        extra.extend([w[0],(w[1]-v)/(.25+c),(w[2]-c)/(.03+c),
                      np.sqrt(np.average(delta**2,weights=wt))])
    return dict(z,x=z["x"][:29]+np.arcsinh(extra).clip(-5,5).tolist())


class Motion(Continuous):
    def __init__(self):
        super().__init__()
        self.head=nn.Sequential(nn.Linear(41,40),nn.Tanh(),nn.Linear(40,20),nn.Tanh(),nn.Linear(20,5))
        nn.init.zeros_(self.head[-1].weight)
        nn.init.zeros_(self.head[-1].bias)
        self.double()


def fit(rows,seed):
    torch.manual_seed(seed)
    net=Motion()
    opt=torch.optim.AdamW(net.parameters(),lr=.003)
    x,d,b,p,u,y=pack(rows)
    counts=Counter(r["id"] for r in rows)
    weights=torch.tensor([1/np.sqrt(counts[r["id"]]) for r in rows],dtype=torch.double)
    weights*=torch.where(d<10,1.7,1.)
    weights/=weights.mean()
    rng=np.random.default_rng(seed)
    for epoch in range(42):
        for i in np.array_split(rng.permutation(len(rows)),8):
            opt.zero_grad()
            s=net(x[i],d[i],b[i])
            err=distance(s,p[i],u[i],y[i])
            # Balance relative accuracy and large misses with a smooth linear penalty.
            loss=(weights[i]*(torch.log1p(err.square())+.045*err/d[i]**1.5)).mean()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
    return net.eval()


@lru_cache(None)
def nets():
    result=[]
    for state in read(ROOT/"weights.json"):
        net=Motion()
        net.load_state_dict({k:torch.tensor(w,dtype=torch.double) for k,w in state.items()})
        result.append(net.eval())
    return result


if __name__=="__main__":
    torch.set_num_threads(1)
    new=[encode(r) for r in read(ROOT/"train.json") if r["p"] is not None]
    base=[r for f in ("original","later","modern") for r in read(OLD/(f+".json")) if r["split"]=="train"]
    rows=[enrich(r) for r in base+new]
    print(len(base),len(new),len(rows),flush=True)
    assert all(r["split"]=="train" for r in rows)
    assert not {r["id"] for r in rows}&{r["id"] for y in (2021,2023,2025) for r in read(ROOT/f"inputs-{y}.json") if r["split"]=="external"}
    trained=[fit(rows,s) for s in (51,52,53)]
    lock(ROOT/"weights.json",[{k:v.tolist() for k,v in n.state_dict().items()} for n in trained])
    for f in ("val","later","modern"):
        r=[z for z in read(OLD/(f+".json")) if z["split"]=="validation"]
        q=np.array([z["truth"] for z in r])
        h=np.array([z["h"] for z in r])
        for arm,p in [("old",positions(r,load_model())),("new",positions([enrich(z) for z in r],nets()))]:
            err=np.linalg.norm(q-p,axis=1)
            print(f,arm,[np.round([np.median(err[h==k]),np.mean(err[h==k])],3) for k in (7,30)])
