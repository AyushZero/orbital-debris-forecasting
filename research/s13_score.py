"""Replay S13 checkpoints then score the same 2009 objects at all horizons."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
import torch
from research.s13_train import FIT, ROOT, DATA, JOBS, MASKS, SCHEDULES, SEEDS, EPOCHS, fold, restore, physical, o
from research.s12_model import environment, integrate, FIXED
from research.s07_freeze import track

DEST = ROOT/"score"
BASE = ("raw","coupled")
ENSEMBLES = tuple(f"{s}-{a}" for s in SCHEDULES for a in MASKS)
ALL = BASE+ENSEMBLES+tuple(f"{s}-{a}-{k}" for s,a,k in JOBS)


@torch.no_grad()
def replay():
    data,x,norm = fold()
    choices = [dict(raw=np.array([0.,0.,.08]),coupled=np.array(r["base"])) for r in data]
    for s,a,k in JOBS:
        name = f"{s}-{a}-{k}"
        folder = FIT/name
        o.g.verify(folder/"complete.json")
        path = folder/f"epoch-{EPOCHS}.pt"
        net,_,history = restore(path,a,k)
        assert torch.load(path,weights_only=True)["norm"]==norm and history[-1]["schedule"]==s
        frozen = o.load(folder/"choices.csv")
        assert len(frozen)==len(data)
        for r,c,row,u in zip(data,choices,frozen,net(*x).numpy()):
            assert (row["id"],row["split"])==(r["id"],r["split"])
            c[name] = physical(c["coupled"],u)
            np.testing.assert_allclose(c[name],[float(row[m]) for m in ("shift","dp","area")],
                                       rtol=0,atol=1e-10)
    for c in choices:
        for m in ENSEMBLES:
            c[m] = np.mean([c[f"{m}-{k}"] for k in SEEDS],axis=0)
    return [(r,c) for r,c in zip(data,choices) if r["split"]=="collision"]


@lru_cache(None)
def setup():
    return o.setup()


def one(job):
    r,choices = job
    k = r["id"]
    path = DEST/(k+".json")
    if path.exists():
        return o.read(path)
    x = track(r["cloud"],k)
    i = o.prefix(x)[0]
    start = x[i,:7]
    np.testing.assert_array_equal(start,r["origin"])
    targets = o.read(DATA/(k+".json"))["targets"]
    j = o.label(x,i,30)
    if j is not None:
        targets["30"] = x[j,:7].tolist()
    initial = o.elements(torch.tensor(start[1:])).numpy()
    net,weather = setup()
    rows = []
    for h,target in targets.items():
        dt = target[0]-start[0]
        assert dt>0
        env = (o.inputs(net,o.context(weather,start,dt,"persistence"))[0]
               if h=="30" else environment(k))
        cache = {}
        for name in (BASE+ENSEMBLES if h=="30" else ALL):
            shift,dp,area = p = tuple(choices[name])
            if p not in cache:
                y = initial.copy()
                y[5] += shift/np.linalg.norm(start[1:4])
                y[0] += dp
                try:
                    z = integrate(y,0.,dt,60.,area,env,FIXED,False)[0]
                    cache[p] = o.rtn(o.cartesian(torch.tensor(z)).numpy(),np.array(target[1:]))
                except ArithmeticError:
                    cache[p] = None
            v = cache[p]
            row = dict(id=k,cloud=r["cloud"],status=r["status"],method=name,horizon=int(h),
                       days=dt/o.DAY,shift=shift,dp=dp,area=area,failed=int(v is None),
                       km=o.g.FAIL_KM,radial=None,along=None,normal=None)
            if v is not None:
                row.update(km=np.linalg.norm(v),radial=v[0],along=v[1],normal=v[2])
            rows.append(row)
    result = dict(coverage=dict(id=k,cloud=r["cloud"],status=r["status"],
                               **{"day"+h:int(h in targets) for h in ("1","3","7","30")}),scores=rows)
    o.atomic(path,result)
    return result


def main():
    torch.set_num_threads(1)
    DEST.mkdir(exist_ok=True)
    old = DATA.parent/"score"
    files = [p/(m+".json") for p in (DATA,FIT,old) for m in ("inputs","complete")]
    for p in files:
        o.g.verify(p)
    o.receipt(DEST/"inputs.json",files+[Path(__file__),Path("research/catalogue_reference.py")])
    jobs = replay()
    assert len(jobs)==105
    prior = {(r["id"],int(r["horizon"])):r for r in o.load(old/"individual.csv") if r["method"]=="coupled"}
    coverage,scores = [],[]
    with ProcessPoolExecutor(5) as pool:
        for idx,((r,_),result) in enumerate(zip(jobs,pool.map(one,jobs)),1):
            c = result["coverage"]
            assert c["id"]==r["id"]
            coverage.append(c)
            for s in result["scores"]:
                if s["horizon"]!=30 and s["method"]=="coupled":
                    b = prior[s["id"],s["horizon"]]
                    assert s["failed"]==int(b["failed"])
                    np.testing.assert_allclose(s["km"],float(b["km"]),rtol=1e-9,atol=1e-6)
                scores.append(s)
            if idx%25==0:
                o.log(f"S13a2/b2 {idx} collision checkpoints checked.")
    o.save_csv(DEST/"coverage.csv",coverage)
    o.save_csv(DEST/"individual.csv",scores)
    o.receipt(DEST/"complete.json",[DEST/"inputs.json",DEST/"coverage.csv",DEST/"individual.csv",
                                   *[DEST/(r["id"]+".json") for r,c in jobs]])
    o.log(f"S13a2/b2 replay and S12 comparison passed, {len(scores)} scores.")


if __name__=="__main__":
    main()
