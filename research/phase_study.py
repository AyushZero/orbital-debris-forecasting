"""Development only. Analytically integrate a neural residual acceleration in orbital phase."""
from collections import Counter
import json
import hashlib
import numpy as np
import torch
from torch import nn
from research.phase_windows import OUT,atomic
from research.catalogue_reference import save_csv
from research.accuracy_fit import interval

SEEDS = (51,52,53)
ARMS = ("first","rolling","balanced","linear","no_history")
EPOCHS = 60


class Residual(nn.Module):
    def __init__(self,linear=False):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(15,3)) if linear else nn.Sequential(
            nn.Linear(15,24),nn.Tanh(),nn.Linear(24,12),nn.Tanh(),nn.Linear(12,3))
        nn.init.zeros_(self.net[-1].weight)
        nn.init.zeros_(self.net[-1].bias)
        self.double()

    def forward(self,x,d,zero,med):
        # ds/dt = v, dv/dt = 2*a + b*exp(-t/7), s(0)=0.
        # s in km, t in days. Drivers use only the origin and earlier TLEs.
        w = self.net(x).tanh()
        scale = (.1+zero.abs()*.25+med.abs()).clamp(max=3.)
        v = w[:,0]*scale
        a = w[:,1]*scale*.5
        b = w[:,2]*med.clamp(-3,3)
        return v*d+a*d.square()+b*7*(d+7*torch.expm1(-d/7))


def pack(rows):
    def col(k):
        return torch.tensor([r[k] for r in rows],dtype=torch.double)
    return tuple(col(k) for k in ("features","days","zero","med","p","u","truth"))


def distance(s,p,u,q):
    angle = (s/p.norm(dim=1))[:,None]
    return (angle.cos()*p+angle.sin()*u-q).norm(dim=1)


def fit(rows,arm,seed,path):
    train = [r for r in rows if r["split"]=="train" and r["p"] is not None and
             (arm!="first" or r["first"])]
    assert all(r["split"]=="train" for r in train)
    torch.manual_seed(seed)
    net = Residual(arm=="linear")
    opt = torch.optim.AdamW(net.parameters(),lr=.004)
    x,d,z,m,p,u,q = pack(train)
    if arm=="no_history":
        x[:,-2:] = 0
    count = Counter(r["id"] for r in train)
    weights = torch.tensor([(4 if arm=="balanced" and r["peri"]<445 else 1)/count[r["id"]]
                            for r in train],dtype=torch.double)
    weights /= weights.mean()
    rng = np.random.default_rng(seed)
    history = []
    for epoch in range(EPOCHS):
        ix = rng.permutation(len(train))
        losses = []
        for i in np.array_split(ix,8):
            opt.zero_grad()
            s = net(x[i],d[i],z[i],m[i])
            err = distance(s,p[i],u[i],q[i])
            cost = (weights[i]*torch.log1p(err.square())).mean()
            cost.backward()
            nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
            losses.append(cost.item())
        history.append(float(np.mean(losses)))
        if (epoch+1)%20==0:
            torch.save(dict(epoch=epoch+1,seed=seed,arm=arm,history=history,model=net.state_dict(),
                            optimizer=opt.state_dict()),path/f"{arm}-{seed}-{epoch+1}.pt")
    return net.eval()


def main():
    torch.set_num_threads(1)
    path = OUT/"models"
    path.mkdir(exist_ok=False)
    source = OUT/"windows.json"
    rows = json.loads(source.read_text())
    val = [r for r in rows if r["split"]=="validation"]
    assert not {r["id"] for r in val}&{r["id"] for r in rows if r["split"]=="train"}
    assert all(r["first"] and r["p"] is not None for r in val)
    atomic(path/"config.json",dict(epochs=EPOCHS,seeds=SEEDS,arms=ARMS,
           data=hashlib.sha256(source.read_bytes()).hexdigest(),code=hashlib.sha256(open(__file__,"rb").read()).hexdigest(),
           unavailable_training=sum(r["p"] is None for r in rows)))
    x,d,z,m,p,u,q = pack(val)
    preds = {"sgp4":torch.zeros_like(d)}
    for arm in ARMS:
        nets = [fit(rows,arm,seed,path) for seed in SEEDS]
        with torch.no_grad():
            features = x.clone()
            if arm=="no_history":
                features[:,-2:] = 0
            shifts = torch.stack([net(features,d,z,m) for net in nets])
            preds[arm] = shifts.mean(0)
            for seed,s in zip(SEEDS,shifts):
                preds[f"{arm}-{seed}"] = s
        print("fit",arm,flush=True)
    atomic(path/"shifts.json",{k:s.tolist() for k,s in preds.items()})
    err = {k:distance(s,p,u,q).numpy() for k,s in preds.items()}
    save_csv(path/"individual.csv",[dict(id=r["id"],cloud=r["cloud"],peri=r["peri"],h=r["h"],
              **{k:v[i] for k,v in err.items()}) for i,r in enumerate(val)])
    table = []
    for h in (7,30):
        mask = np.array([r["h"]==h for r in val])
        ref = err["sgp4"][mask]
        for k,v in err.items():
            a = v[mask]
            lo,hi = interval(a,ref,[r for r in val if r["h"]==h])
            row = dict(h=h,method=k,n=len(a),median=np.median(a),mean=a.mean(),p90=np.quantile(a,.9),
                       wins=int(sum(a<ref)),paired=np.median(a-ref),low=lo,high=hi)
            table.append(row)
            if "-" not in k:
                print(h,k,np.round(list(row.values())[3:],3),flush=True)
    save_csv(path/"summary.csv",table)
    atomic(path/"complete.json",{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in path.iterdir()})


if __name__=="__main__":
    main()
