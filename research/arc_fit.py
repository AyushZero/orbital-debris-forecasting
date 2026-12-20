"""Independent phase ODE. Time is days, along-track distance is km."""
from collections import Counter
import numpy as np
import torch
from torch import nn
from research.arc_motion import OUT,read,CLEAN,DAY,R,atomic
from research.phase_study import distance,save_csv,interval
from research.full_train import FAIL


def encode(r,weather):
    t,b = np.array(r["t"]),np.array(r["res"])
    p,f,g,h,k,L = r["y"]
    e = np.hypot(f,g)
    alt = (p/(1+e)-R)/1000
    inc = 2*np.arctan(np.hypot(h,k))
    # At the origin the state is fixed. Estimate velocity bias and secular drag curvature.
    A = np.column_stack((t,t*t))
    v,a = np.linalg.lstsq(A,b,rcond=None)[0]
    resid = b-A@[v,a]
    mad = np.median(abs(resid))
    weight = 1/np.hypot(1,resid/(.5+2*mad))
    vr,ar = np.linalg.lstsq(A*weight[:,None],b*weight,rcond=None)[0]
    recent = np.exp(t/5)
    vs,ass = np.linalg.lstsq(A*recent[:,None],b*recent,rcond=None)[0]
    offset,vi,ai = np.linalg.lstsq(np.column_stack((np.ones(len(t)),A)),b,rcond=None)[0]
    day = int(r["origin"]//DAY)
    w = np.array([weather[str(day-i)][:2] for i in range(1,15)])
    F,ap = w.mean(axis=0)
    weather_features = [(F-90)/40,(w[0,0]-F)/10,ap/15,(w[:3,1].mean()-ap)/10]
    vals = [v/10,a*3,mad,resid[-2],np.max(abs(resid)),vr-v,10*(ar-a),vs-v,
            10*(ass-a),offset,vi-v,10*(ai-a),t[-2]]
    x = [(alt-600)/250,e*20,np.cos(inc),len(t)/20,-t[0]/14,
         *np.arcsinh(vals),*weather_features]
    return dict(**r,x=np.clip(x,-6,6).tolist(),v=v,a=a,alt=alt)


class Motion(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(22,24),nn.Tanh(),nn.Linear(24,12),nn.Tanh(),nn.Linear(12,3))
        nn.init.zeros_(self.net[-1].weight)
        nn.init.zeros_(self.net[-1].bias)
        self.double()

    def forward(self,x,d,v,a):
        # s'(0)=v+dv, s''=2*(a+da)+j*t. Analytic integral avoids solver error.
        dv,da,j = self.net(x).tanh().unbind(1)
        scale = .08+.45*a.abs().clamp(max=8)
        return (v+2*dv)*d+(a+da*scale)*d*d+j*scale*d**3/60


def pack(rows):
    return [torch.tensor([r[k] for r in rows],dtype=torch.double)
            for k in ("x","days","v","a","p","u","truth")]


def fit(rows,mode,seed):
    torch.manual_seed(seed)
    net = Motion()
    opt = torch.optim.AdamW(net.parameters(),lr=.003)
    x,d,v,a,p,u,q = pack(rows)
    counts = Counter(r["id"] for r in rows)
    weights = torch.tensor([(2 if mode=="low" and r["alt"]<445 else 1)/
                    counts[r["id"]] for r in rows],dtype=torch.double)
    if mode=="long":
        weights *= torch.where(d>20,3.,1.)
    weights /= weights.mean()
    rng = np.random.default_rng(seed)
    for _ in range(45):
        for i in np.array_split(rng.permutation(len(rows)),8):
            opt.zero_grad()
            s = net(x[i],d[i],v[i],a[i])
            err = distance(s,p[i],u[i],q[i])
            loss = (weights[i]*torch.log1p(err.square())).mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
    return net.eval()


def evaluate(val,train,arms):
    good = [r for r in val if r["p"] is not None]
    x,d,v,a,p,u,q = pack(good)
    results = [dict(id=r["id"],h=r["h"],cloud=r["cloud"],alt=r["alt"]) for r in val]
    for name in arms:
        if name=="linear":
            s = v*d
        elif name=="physical":
            s = v*d+a*d*d
        else:
            subset = [r for r in train if name in ("rolling","low") or not r["index"]]
            nets = [fit(subset,name,seed) for seed in (51,52,53)]
            atomic(OUT/(name+".json"),[{k:w.tolist() for k,w in net.state_dict().items()} for net in nets])
            with torch.no_grad():
                s = torch.stack([net(x,d,v,a) for net in nets]).mean(0)
        it = iter(distance(s,p,u,q).tolist())
        for row,r in zip(results,val):
            row[name] = next(it) if r["p"] is not None else FAIL
        for h in (7,30):
            e = np.array([r[name] for r in results if r["h"]==h])
            print(name,h,np.round([np.median(e),e.mean(),np.quantile(e,.9)],3),flush=True)
    save_csv(OUT/"validation.csv",results)


if __name__=="__main__":
    torch.set_num_threads(1)
    weather = read(CLEAN/"weather.json")
    val = [encode(r,weather) for r in read(OUT/"val.json")]
    train = [encode(r,weather) for file in ("train","extra") for r in read(OUT/(file+".json"))
             if r["p"] is not None]
    assert len(val)==569 and all(r["split"]=="train" for r in train)
    assert not {r["id"] for r in train}&{r["id"] for r in val}
    print(len(train),Counter((r["index"],r["alt"]<445) for r in train))
    evaluate(val,train,["linear","physical","first","long","rolling","low"])
