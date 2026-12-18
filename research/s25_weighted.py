"""Development-only temporal and robust weighting of the S20 physical fit."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from research import s20_fit as base
from research.s20_fit import o,seal,AREA

ROOT = Path("results/s25-v1")
PANELS = ("source","collision","full")
METHODS = ("coupled","recent","robust","both")


def weighted(J,b,t,method):
    if method not in METHODS:
        raise ValueError(method)
    age = (t[-1]-t)/o.DAY
    weights = np.exp2(-age/4.) if method in ("recent","both") else np.ones_like(age)
    weights /= weights.mean()
    huber = np.ones_like(weights)
    steps = 5 if method in ("robust","both") else 0
    for i in range(steps+1):
        scale = np.sqrt(weights*huber)
        d = o.solve(J*scale[:,None],b*scale,AREA,[0,1,2])
        if i<steps:
            huber = 4000/np.maximum(4000,abs(b+J@d))
    return d,int((huber<1).sum())


def estimate(x,net,weather):
    t = x[:,0]-x[0,0]
    if len(t)<4 or t[-1]<5*o.DAY:
        status,pair = "sparse",None
    else:
        status,pair = base.design(x,t,AREA,base.environment(x,net,weather),True)
    params,counts = {},{}
    for m in METHODS:
        d,n = weighted(*pair,t,m) if pair else (np.zeros(3),0)
        params[m] = [d[0],d[1],1+d[2],1+d[2]]
        counts[m] = n
    return status,params,counts


def one(r):
    k,p = r["id"],r["panel"]
    path = ROOT/f"{p}-{k}.json"
    receipt = path.with_suffix(".sha.json")
    if receipt.exists():
        o.g.verify(receipt)
        return o.read(path)
    x = base.prefix(r)
    if p!="full":
        x = base.split(x)
    status,params,counts = estimate(x,*base.setup())
    old = o.read(base.ROOT/p/"score"/(k+".json"))
    ctrl = next(row for row in old if row["method"]=="coupled")
    assert x[-1,0]==ctrl["origin"] and status==ctrl["status"]
    np.testing.assert_allclose(params["coupled"],[ctrl[a] for a in ("shift","dp","drag","solar")])
    if p=="full":
        track = np.load(o.data.CLEAN/(k+".npy"))
        target = track[o.label(track,len(x)-1,30)]
    else:
        target = base.prefix(r)[-1]
    dt = target[0]-x[-1,0]
    assert dt/o.DAY==ctrl["days"]
    pred = base.forecast(x[-1],dt,params)
    rows = []
    for m,y in pred.items():
        shift,dp,mult,_ = params[m]
        rows.append(dict(**r,method=m,status=status,shift=shift,dp=dp,area=mult*AREA,
                         n=len(x),downweighted=counts[m],km=base.error(y,target),failed=int(y is None)))
    np.testing.assert_allclose(rows[0]["km"],ctrl["km"],atol=1e-5,rtol=1e-8)
    assert rows[0]["failed"]==ctrl["failed"]
    o.atomic(path,rows)
    o.receipt(receipt,[ROOT/"inputs.json",path])
    return rows


def main():
    ROOT.mkdir(exist_ok=True)
    lock = Path("results/s22-v1/lock-v2")
    paths = [lock/"complete.json",base.EXTRA/"locked.json"]
    jobs = []
    for p in PANELS:
        rows = base.records(p)
        jobs.extend(rows)
        paths += [base.ROOT/p/stage/f"{s}.json" for stage in ("fit","score") for s in ("inputs","complete")]
        paths += [base.ROOT/p/"score"/(r["id"]+".sha.json") for r in rows]
    for path in paths:
        o.g.verify(path)
    assert len(jobs)==295 and not {r["id"] for r in jobs}&{r["id"] for r in o.read(lock/"ids.json")}
    seal(ROOT/"inputs.json",paths+[Path(__file__),Path("S25_PROTOCOL.md"),Path(base.__file__)])
    rows = []
    with ProcessPoolExecutor(5) as pool:
        for j,part in enumerate(pool.map(one,jobs),1):
            rows.extend(part)
            if j in (85,190,295):
                o.log(f"S25a verified {j}/295 controls and paired variants.")
    o.save_csv(ROOT/"individual.csv",rows)
    seal(ROOT/"complete.json",[ROOT/"inputs.json",ROOT/"individual.csv",*sorted(ROOT.glob("*.sha.json"))])


if __name__=="__main__":
    main()
