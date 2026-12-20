"""Independent phase ODE with history screening and extended vacuum gravity domain."""
from research.arc_fit import (np,torch,Motion,fit,encode,pack,distance,save_csv,OUT,read,
                             CLEAN,DAY,FAIL,atomic)
from research.arc_motion import arc
from research.accuracy_fit import interval
import csv

DEST = OUT/"robust"


def screen(r):
    # Detect an inconsistent older arc using only a quadratic fit on the newer part.
    t,b = np.asarray(r["t"]),np.asarray(r["res"])
    if len(t)>=6 and np.max(abs(b))>100:
        A = np.column_stack((t,t*t))
        for i in range(len(t)-4,0,-1):
            if -t[i]<2:
                continue
            w = np.linalg.lstsq(A[i:],b[i:],rcond=None)[0]
            residual = abs(b-A@w)
            scale = max(5.,np.max(residual[i:]))
            if residual[i-1]>max(100.,12*scale*(t[i-1]/t[i])**2):
                return dict(r,t=r["t"][i:],res=r["res"][i:])
    return r


def repair(rows):
    data = []
    for r in rows:
        if r["status"]!="ok" or r["p"] is None:
            x = np.load(CLEAN/(r["id"]+".npy"))[:,:7]
            end = np.searchsorted(x[:,0],r["origin"])+1
            x = x[end-len(r["t"]):end]
            assert x[-1,0]==r["origin"]
            hist,[(p,u)] = arc(x,[r["days"]],True)
            r = dict(r,**hist,p=p,u=u)
        data.append(screen(r))
    return data


def load(mode):
    models = []
    path = DEST/(mode+".json")
    if mode=="rolling" and not path.exists():
        path = OUT.parent.parent/"examples"/"arc_rolling.json"
    for weights in read(path):
        net = Motion()
        net.load_state_dict({k:torch.tensor(w,dtype=torch.double) for k,w in weights.items()})
        models.append(net.eval())
    return models


@torch.no_grad()
def shift(nets,x,d,v,a):
    return torch.stack([net(x,d,v,a) for net in nets]).mean(0)


if __name__=="__main__":
    torch.set_num_threads(1)
    DEST.mkdir(exist_ok=True)
    weather = read(CLEAN/"weather.json")
    train = [encode(r,weather) for f in ("train","extra") for r in repair(read(OUT/(f+".json")))
             if r["p"] is not None]
    val = [encode(r,weather) for r in repair(read(OUT/"val.json"))]
    assert all(r["split"]=="train" for r in train) and all(r["split"]=="validation" for r in val)
    assert len(val)==569 and not {r["id"] for r in train}&{r["id"] for r in val}
    print("train",len(train),"val",len(val),flush=True)
    x,d,v,a,p,u,q = pack([r for r in val if r["p"] is not None])
    with (OUT.parent/"orbit-study-v1/fits/validation.csv").open() as f:
        baseline = {(r["id"],int(r["h"])):float(r["sgp4"]) for r in csv.DictReader(f)}
    scores = [dict(id=r["id"],h=r["h"],cloud=r["cloud"],alt=r["alt"],sgp4=baseline[r["id"],r["h"]]) for r in val]
    for mode in ("physical","rolling","long"):
        if mode=="physical":
            s = v*d+a*d*d
        else:
            nets = [fit(train,mode,seed) for seed in (51,52,53)]
            atomic(DEST/(mode+".json"),[{k:w.tolist() for k,w in net.state_dict().items()} for net in nets])
            s = shift(load(mode),x,d,v,a)
        it = iter(distance(s,p,u,q).tolist())
        for score,r in zip(scores,val):
            score[mode] = next(it) if r["p"] is not None else FAIL
        for h in (7,30):
            sub = [r for r in scores if r["h"]==h]
            e,b = [np.array([r[k] for r in sub]) for k in (mode,"sgp4")]
            print(mode,h,np.round([np.median(e),e.mean(),np.quantile(e,.9),sum(e==FAIL),
                sum(e<b),*interval(e,b,sub)],3),flush=True)
        save_csv(DEST/"validation.csv",scores)
