"""Match timestamps only after parameter lock and seal forecasts before scoring."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from research.s22_fit import ROOT,LOCK,FIT,DEST,history,METHODS,base,o,seal

OUT = ROOT/"forecast"


def match(times,origin,h):
    tol = {7:.5,30:1.}[h]
    i = int(np.argmin(abs(times-origin-h*o.DAY)))
    if abs(times[i]-origin-h*o.DAY)>tol*o.DAY:
        return None
    return float(times[i])


def one(job):
    k,params,epochs = job
    file = OUT/(k+".json")
    receipt = OUT/(k+".sha.json")
    if receipt.exists():
        o.g.verify(receipt)
        return o.read(file)
    start = history(k)[-1]
    rows = []
    for h in (7,30):
        target = epochs[str(h)]
        if target is None:
            continue
        dt = target-start[0]
        names = ("coupled","wide","s13")
        p = base.forecast(start,dt,{m:params[m] for m in names})
        choice = params["inner"]["choice"]
        assert params[choice]==params["selected"]
        p["selected"] = p[choice]
        for m in METHODS:
            rows.append(dict(id=k,method=m,horizon=h,epoch=target,days=dt/o.DAY,
                       status=params["status"],choice=choice,
                       position=None if p[m] is None else p[m].tolist()))
    o.atomic(file,rows)
    o.receipt(receipt,[OUT/"timestamps.json",file])
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    paths = [LOCK/"complete.json",FIT/"inputs.json",FIT/"features.json",FIT/"complete.json",
             DEST/"complete.json",*sorted(FIT.glob("*.sha.json"))]
    for p in paths:
        o.g.verify(p)
    seal(OUT/"inputs.json",paths+[Path(__file__)])
    choices = o.read(FIT/"choices.json")
    epochs = {}
    for r in o.read(LOCK/"ids.json"):
        k = r["id"]
        t = np.load(DEST/"tracks"/(k+".npy"),mmap_mode="r")[:,0]
        epochs[k] = {str(h):match(t,r["origin"],h) for h in (7,30)}
    assert choices.keys()==epochs.keys()
    path = OUT/"epochs.json"
    if path.exists():
        assert o.read(path)==epochs
    else:
        o.atomic(path,epochs)
    seal(OUT/"timestamps.json",[OUT/"inputs.json",path])
    with ProcessPoolExecutor(5) as pool:
        results = list(pool.map(one,[(k,choices[k],e) for k,e in epochs.items()]))
    files = [OUT/(k+".sha.json") for k in epochs]
    seal(OUT/"complete.json",[OUT/"timestamps.json",*files])
    o.log(f"S22b sealed {sum(map(len,results))} forecasts before reference position scoring.")


if __name__=="__main__":
    main()
