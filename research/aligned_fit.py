"""Aligned refit with a decaying drag transient and tail-sensitive objective."""
import csv
from collections import Counter
from research.aligned_data import DEST
from research.arc_robust import screen,shift
from research.arc_fit import (np,torch,nn,Motion,pack,read,OUT,CLEAN,encode,fit,
                              FAIL,distance,save_csv,atomic)
from research.full_train import digest,lock


class Drag(Motion):
    def __init__(self):
        super().__init__()
        self.net[0]=nn.Linear(26,24).double()
        self.net[-1]=nn.Linear(12,4).double()
        nn.init.zeros_(self.net[-1].weight)
        nn.init.zeros_(self.net[-1].bias)

    def forward(self,x,d,v,a):
        dv,da,j,transient=self.net(x).tanh().unbind(1)
        scale=.08+.45*a.abs().clamp(max=8)
        # Analytic response to extra acceleration decaying over three days.
        gate=torch.sigmoid((-x[:,0]-.6)*6)
        response=3*(d+3*torch.expm1(-d/3))
        return ((v+2*dv)*d+(a+da*scale)*d*d+j*scale*d**3/60+
                gate*transient*response*a.abs().clamp(max=30))


def features(r,w):
    r=encode(screen(r),w)
    # Weather persistence and variation, using only complete days before issue.
    day=int(r["origin"]//86400)
    flux,ap=np.array([w[str(day-i)][:2] for i in range(1,28)]).T
    low=np.exp(np.clip((445-r["alt"])/65,-6,4))
    extra=[np.log1p(low),np.arcsinh(low*r["a"]),np.log1p(ap.std()/10),
           np.arcsinh((flux[:3].mean()-flux.mean())/10)]
    r["x"]+=np.clip(extra,-6,6).tolist()
    return r


def train_drag(rows,seed,tail):
    torch.manual_seed(seed)
    net=Drag()
    opt=torch.optim.AdamW(net.parameters(),lr=.003)
    x,d,v,a,p,u,q=pack(rows)
    counts=Counter(r["id"] for r in rows)
    wt=torch.tensor([1/counts[r["id"]] for r in rows],dtype=torch.double)
    wt/=wt.mean()
    rng=np.random.default_rng(seed)
    for _ in range(45):
        for i in np.array_split(rng.permutation(len(rows)),8):
            opt.zero_grad()
            err=distance(net(x[i],d[i],v[i],a[i]),p[i],u[i],q[i])
            loss=torch.log1p(err.square())
            if tail:
                loss=loss+.12*err/(1+d[i]**1.5)
            (wt[i]*loss).mean().backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
    return net.eval()


def models(name):
    nets=[]
    for weights in read(DEST/(name+".json")):
        net=Motion() if name=="aligned" else Drag()
        net.load_state_dict({k:torch.tensor(w,dtype=torch.double) for k,w in weights.items()})
        nets.append(net.eval())
    return nets


def main():
    torch.set_num_threads(1)
    w=read(CLEAN/"weather.json")
    train=[features(r,w) for r in read(DEST/"train.json") if r["p"] is not None and r["status"]=="ok"]
    val=[features(r,w) for r in read(OUT/"aligned.json")]
    assert all(r["split"]=="train" for r in train) and all(r["split"]=="validation" for r in val)
    assert len(val)==569 and not {r["id"] for r in train}&{r["id"] for r in val}
    print(len(train),sum(r["alt"]<445 for r in train),flush=True)
    x,d,v,a,p,u,q=pack(val)
    with (OUT/"robust/validation.csv").open() as f:
        baseline={(r["id"],int(r["h"])):float(r["sgp4"]) for r in csv.DictReader(f)}
    with (OUT/"aligned.csv").open() as f:
        old={(r["id"],int(r["h"])):float(r["km"]) for r in csv.DictReader(f)}
    scores=[dict(id=r["id"],cloud=r["cloud"],h=r["h"],alt=r["alt"],
            old=old[r["id"],r["h"]],sgp4=baseline[r["id"],r["h"]]) for r in val]
    # Equal horizons. Combine relative median, mean and 90th percentile vs prior model.
    def metrics(name,h):
        e=np.array([r[name] for r in scores if r["h"]==h])
        return np.array([np.median(e),e.mean(),np.quantile(e,.9)])
    ratings={"old":1.}
    for name in ("aligned","drag","tail"):
        if name=="aligned":
            base=[dict(r,x=r["x"][:22]) for r in train]
            nets=[fit(base,"rolling",s) for s in (51,52,53)]
        else:
            nets=[train_drag(train,s,name=="tail") for s in (51,52,53)]
        atomic(DEST/(name+".json"),[{k:w.tolist() for k,w in net.state_dict().items()} for net in nets])
        s=shift(models(name),x[:,:22] if name=="aligned" else x,d,v,a)
        for row,e in zip(scores,distance(s,p,u,q).tolist()):
            row[name]=e
        ratings[name]=float(np.mean([metrics(name,h)/metrics("old",h) for h in (7,30)]))
        print(name,ratings[name],*[metrics(name,h) for h in (7,30)],flush=True)
    save_csv(DEST/"validation.csv",scores)
    winner=min(ratings,key=ratings.get)
    path=OUT/"robust/rolling.json" if winner=="old" else DEST/(winner+".json")
    lock(DEST/"selected.json",dict(winner=winner,ratings=ratings,sha=digest(path)))
    print(winner)


if __name__=="__main__":
    main()
