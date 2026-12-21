"""Continuous orbit-averaged drag ODE solved with differentiable Gauss quadrature."""
import csv
from collections import Counter
import numpy as np
import torch
from torch import nn
from research.dynamic_history import ROOT,read,lock,prepare
from research.transfer_fit import DEST,digest,FAIL
from research.phase_study import distance,save_csv

class Continuous(nn.Module):
    def __init__(self,order=12):
        super().__init__()
        self.head=nn.Sequential(nn.Linear(29,32),nn.Tanh(),nn.Linear(32,16),nn.Tanh(),nn.Linear(16,5))
        nn.init.zeros_(self.head[-1].weight)
        nn.init.zeros_(self.head[-1].bias)
        nodes,weights=np.polynomial.legendre.leggauss(order)
        self.register_buffer("nodes",torch.from_numpy((1+nodes)/2),persistent=False)
        self.register_buffer("weights",torch.from_numpy(weights/2),persistent=False)
        self.double()

    def dynamics(self,x,d,base):
        # s is along-track distance in km. c is half the phase acceleration
        # at mean density, in km/day^2. beta is effective Cd A/m.
        s,v,c,rate,axis,speed=base.unbind(1)
        dv,db,trans,slow,weather=self.head(x).tanh().unbind(1)
        t=d[:,None]*self.nodes
        # d(log beta)/dt = transient*exp(-t/3)/3 + slow*exp(-t/20)/20.
        log_beta_ratio=(db[:,None]*1.2-trans[:,None]*torch.expm1(-t/3)
                        -slow[:,None]*torch.expm1(-t/20))
        # Persistence relaxing to fitted historical density, no future drivers.
        density=1+(rate[:,None]-1)*torch.exp(-t/(3*torch.exp(weather[:,None])))
        # Local scale-height approximation to orbital decay feedback. Limit exponential
        # extrapolation outside the fitted history; this is not a reentry model.
        drop_rate=4*c*axis/(3*speed)
        density=density*torch.exp((drop_rate[:,None]*t/65).clamp(max=.7))
        accel=2*c[:,None]*log_beta_ratio.exp()*density
        initial=v+dv*(1.5+3*c.clamp(max=15))
        return s,initial,accel,log_beta_ratio

    def forward(self,x,d,base):
        s,v,accel,_=self.dynamics(x,d,base)
        # Integrate s'' = accel(t) via s(d)=s(0)+v(0)d+integral (d-t)accel(t)dt.
        return s+v*d+d.square()*(accel*(1-self.nodes)*self.weights).sum(1)


def pack(rows,labels=True):
    keys=["x","days","base","p","u"]+(["truth"] if labels else [])
    return [torch.tensor([r[k] for r in rows],dtype=torch.double) for k in keys]


def fit(rows,seed):
    torch.manual_seed(seed)
    net=Continuous()
    optimizer=torch.optim.AdamW(net.parameters(),lr=.004,weight_decay=.02)
    x,d,b,p,u,q=pack(rows)
    counts=Counter(r["id"] for r in rows)
    wt=torch.tensor([1/counts[r["id"]]**.5 for r in rows],dtype=torch.double)
    wt/=wt.mean()
    rng=np.random.default_rng(seed)
    for _ in range(35):
        for i in np.array_split(rng.permutation(len(rows)),8):
            optimizer.zero_grad()
            pred=net(x[i],d[i],b[i])
            err=distance(pred,p[i],u[i],q[i])
            loss=(wt[i]*(torch.log1p(err.square())+.03*err/(1+d[i]**1.5))).mean()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            optimizer.step()
    return net.eval()


def load_model(name="full",order=12):
    nets=[]
    for state in read(ROOT/(name+".json")):
        net=Continuous(order)
        net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in state.items()})
        nets.append(net.eval())
    return nets


@torch.no_grad()
def positions(rows,nets):
    x,d,b,p,u=pack(rows,False)
    s=torch.stack([net(x,d,b) for net in nets]).mean(0)
    phi=(s/p.norm(dim=1))[:,None]
    return (p*phi.cos()+u*phi.sin()).numpy()


def main():
    torch.set_num_threads(1)
    prepare("modern",read(ROOT/"states-2024.json"))
    sets=[read(ROOT/(name+".json")) for name in ("original","later","modern")]
    train=[r for group in sets for r in group if r["split"]=="train"]
    val=[read(ROOT/"val.json")]+[[r for r in g if r["split"]=="validation"] for g in sets[1:]]
    assert not {r["id"] for r in train}&{r["id"] for g in val for r in g}
    assert not {r["id"] for r in train}&{r["id"] for r in read(ROOT/"inputs-2025.json")}
    print(len(train),list(map(len,val)),flush=True)
    with (DEST/"validation.csv").open() as f:
        sgp={(r["id"],int(r["h"])):float(r["sgp4"]) for r in csv.DictReader(f)}
    scores=[]
    for year,g in zip(("original","2022","2024"),val):
        for r in g:
            score=sgp[r["id"],r["h"]] if year=="original" else (FAIL if r["sgp4"] is None else float(np.linalg.norm(np.subtract(r["sgp4"],r["truth"]))))
            scores.append(dict(year=year,id=r["id"],h=r["h"],cloud=r["cloud"],sgp4=score))
    for name,subset in (("full",train),("early",[r for r in train if r["origin"]<1704067200])):
        if not (ROOT/(name+".json")).exists():
            nets=[fit(subset,s) for s in (51,52,53)]
            lock(ROOT/(name+".json"),[{k:w.tolist() for k,w in net.state_dict().items()} for net in nets])
        nets=load_model(name)
        joined=sum(val,[])
        predictions=positions(joined,nets)
        for rec,r,pos in zip(scores,joined,predictions):
            rec[name]=float(np.linalg.norm(pos-r["truth"]))
        print(name,len(subset),flush=True)
    save_csv(ROOT/"validation.csv",scores)
    for year in ("original","2022","2024"):
        for h in (7,30):
            sub=[r for r in scores if r["year"]==year and r["h"]==h]
            print(year,h,len(sub),[round(float(np.median([r[k] for r in sub])),3) for k in ("early","full","sgp4")])


if __name__=="__main__":
    main()
