"""Validation diagnosis only. Vary drag without refitting or changing solar pressure."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from research import full_train as f
from research.s19_replay import drift

ROOT = Path("results/full-train-v1")
OUT = Path("results/phase-study-v1")


def one(job):
    r,p = job
    k = r["id"]
    path = OUT/"physics"/(k+".json")
    if path.exists():
        return f.o.read(path)
    with np.load(ROOT/"prepared"/(k+".npz")) as data:
        env = (*[data[f"arr_{j}"] for j in range(4)],data["arr_4"].item())
    x = np.load(f.CLEAN/(k+".npy"))
    start = np.array(r["start"])
    times = np.array(list(r["epochs"].values()))-r["origin"]
    target = x[np.searchsorted(x[:,0],list(r["epochs"].values()))]
    scores = []
    for method,params,mult in (("full",p,1.),("coupled",r["base"],1.),
                               ("half",r["base"],.5),("double",r["base"],2.)):
        y = f.o.elements(torch.tensor(start)).numpy()
        y[0] += params[1]
        y[5] += params[0]/np.linalg.norm(start[:3])
        stream = drift(y,params[2],f.base.drag_env(env,mult),60.,times)
        for h,t in zip(r["epochs"],target):
            z,_ = next(stream,(None,None))
            rtn = f.o.rtn(z,t[1:7]) if z is not None else [None]*3
            scores.append(dict(id=k,h=h,method=method,cloud=r["cloud"],fit=r["status"],
                               km=float(np.linalg.norm(rtn)) if z is not None else f.FAIL,
                               failed=int(z is None),radial=rtn[0],along=rtn[1],normal=rtn[2]))
    f.atomic(path,scores)
    return scores


def main():
    torch.set_num_threads(1)
    (OUT/"physics").mkdir(parents=True,exist_ok=True)
    rows = [f.o.read(ROOT/"prepared"/(r["id"]+".json")) for r in f.o.read(ROOT/"split.json")
            if r["split"]=="validation"]
    assert len(rows)==350 and all(r["split"]=="validation" for r in rows)
    p = f.corrections(rows,f.o.read(ROOT/"frozen.json"))
    scores = []
    with ProcessPoolExecutor(4) as pool:
        for i,part in enumerate(pool.map(one,zip(rows,p)),1):
            scores.extend(part)
            if i%50==0:
                print(i,flush=True)
    f.save_csv(OUT/"physics.csv",scores)
    for h in ("7","30"):
        for m in ("coupled","full","half","double"):
            a = [r for r in scores if r["method"]==m and r["h"]==h]
            good = [[abs(r[k]) for k in ("radial","along","normal")] for r in a if not r["failed"]]
            print(h,m,len(a),np.median([r["km"] for r in a]),np.median(good,axis=0),len(a)-len(good))


if __name__=="__main__":
    main()
