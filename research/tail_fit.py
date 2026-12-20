"""Freeze a numerical neural correction and a separate SGP4 hybrid with downside loss."""
from collections import Counter
import json
from pathlib import Path
import numpy as np
import torch
from research.phase_study import Residual,SEEDS,pack,distance,save_csv,interval
from research.phase_compare import cap
from research.free_orbit import OUT,atomic
from research.full_train import digest,FAIL

SOURCES = {"own":OUT/"numerical.json","hybrid":Path("results/phase-study-v1/windows.json")}


def motion(net,arm,x,d,z,m):
    if arm=="hybrid":
        return net(x,d,z,m)
    # Independent augmented dynamics. s'=v, v'=2a+b exp(-t/7), km/day units.
    w = net.net(x).tanh()
    return 8*w[:,0]*d + .5*w[:,1]*d.square() + w[:,2]*7*(d+7*torch.expm1(-d/7))


def correction(net,arm,x,d,z,m,p):
    delta = motion(net,arm,x,d,z,m)
    return cap(delta,d,p) if arm=="hybrid" else delta


def fit_seed(rows,arm,seed,path):
    torch.manual_seed(seed)
    net = Residual()
    opt = torch.optim.AdamW(net.parameters(),lr=.004)
    x,d,z,m,p,u,q = pack(rows)
    base = (p-q).norm(dim=1)
    count = Counter(r["id"] for r in rows)
    weights = torch.tensor([1/count[r["id"]] for r in rows],dtype=torch.double)
    weights /= weights.mean()
    history = []
    rng = np.random.default_rng(seed)
    for epoch in range(60):
        losses = []
        for i in np.array_split(rng.permutation(len(rows)),8):
            opt.zero_grad()
            s = correction(net,arm,x[i],d[i],z[i],m[i],p[i])
            err = distance(s,p[i],u[i],q[i])
            # Extra penalty per kilometre of regression, increasing beyond a daily allowance.
            excess = (err-base[i]).relu()/(1+d[i])
            loss = (weights[i]*(torch.log1p(err.square())+.2*excess+.04*excess.square())).mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
            losses.append(loss.item())
        history.append(float(np.mean(losses)))
        if (epoch+1)%20==0:
            torch.save(dict(epoch=epoch+1,arm=arm,seed=seed,history=history,optimizer=opt.state_dict(),
                            model=net.state_dict()),path/f"{arm}-{seed}-{epoch+1}.pt")
    return {k:v.tolist() for k,v in net.state_dict().items()}


def load_models(weights):
    result = []
    for state in weights:
        net = Residual()
        net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in state.items()})
        result.append(net.eval())
    return result


@torch.no_grad()
def infer(ensemble,arm,rows):
    x,d,z,m,p,u = [torch.tensor([r[k] for r in rows],dtype=torch.double)
                   for k in ("features","days","zero","med","p","u")]
    shifts = torch.stack([correction(net,arm,x,d,z,m,p) for net in ensemble])
    phi = (shifts.mean(0)/p.norm(dim=1))[:,None]
    return (p*phi.cos()+u*phi.sin()).numpy()


def main():
    torch.set_num_threads(1)
    folder = OUT/"fits"
    folder.mkdir(exist_ok=False)
    config = dict(seeds=SEEDS,epochs=60,inputs={str(p):digest(p) for p in [*SOURCES.values(),Path(__file__)]})
    atomic(folder/"config.json",config)
    scores = {}
    for arm,path in SOURCES.items():
        rows = json.loads(path.read_text())
        train = [r for r in rows if r["split"]=="train" and r["p"] is not None]
        val = [r for r in rows if r["split"]=="validation"]
        assert not {r["id"] for r in train}&{r["id"] for r in val}
        weights = [fit_seed(train,arm,seed,folder) for seed in SEEDS]
        atomic(folder/(arm+".json"),weights)
        good = [r for r in val if r["p"] is not None]
        predicted = iter(infer(load_models(weights),arm,good))
        for r in val:
            key = (r["id"],r["h"])
            row = scores.setdefault(key,dict(id=r["id"],cloud=r["cloud"],h=r["h"]))
            for method in (arm, "coupled" if arm=="own" else "sgp4"):
                if r["p"] is None:
                    row[method] = FAIL
                else:
                    pos = next(predicted) if method==arm else np.array(r["p"])
                    row[method] = np.linalg.norm(pos-r["truth"])
        print(arm,len(train),len(val),flush=True)
    assert len(scores)==569
    save_csv(folder/"validation.csv",list(scores.values()))
    for h in (7,30):
        sub = [v for v in scores.values() if v["h"]==h]
        for method,ref in (("own","coupled"),("own","sgp4"),("hybrid","sgp4")):
            a,b = [np.array([r[k] for r in sub]) for k in (method,ref)]
            print(h,method,ref,np.round([np.median(a),np.median(b),a.mean(),np.quantile(a,.9),
                  sum(a<b),*interval(a,b,sub),max(a-b)],3))
    atomic(folder/"complete.json",{p.name:digest(p) for p in folder.iterdir()})


if __name__=="__main__":
    main()
