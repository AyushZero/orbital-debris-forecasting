"""Freeze parameter predictions without held targets and replay S14 forecasts."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from research.s14_train import ROOT,FIT,ARMS,SEEDS,EPOCHS,old,fold,change,inputs,restore,DATA,o
from research.s13_score import track,setup,environment,integrate,FIXED,DEST as PREV

DEST = ROOT/"score"
CASES = ("native","drop","plus","minus")
METHODS = ("base","clean","guard",*ARMS,"candidate","joint-12","joint-13")


def weak(base):
    phase,p,a = base
    return int(sum([np.isclose(abs(phase),3000),np.isclose(abs(p),60),
                    np.isclose(a,.008) or np.isclose(a,.2)])>=2)


def variants(rows,x,norm,models):
    features = inputs(rows,x,norm)
    out = [dict(base=r["base"]) for r in rows]
    for name in ("clean",*ARMS):
        for seed in SEEDS:
            y = models[name,seed](*features).detach().numpy()
            for r,c,u in zip(rows,out,y):
                c[f"{name}-{seed}"] = old.physical(np.array(r["base"]),u).tolist()
        for c in out:
            c[name] = np.mean([c[f"{name}-{s}"] for s in SEEDS],axis=0).tolist()
    for r,c in zip(rows,out):
        c["guard"] = c["clean"] if r["status"]=="ok" else c["base"]
        c["candidate"] = c["joint"] if r["status"]=="ok" else c["base"]
    return [{m:c[m] for m in METHODS} for c in out]


@torch.no_grad()
def freeze():
    data,x,norm = fold()
    models = {}
    paths = []
    for name,arm in {"clean":"joint",**ARMS}.items():
        for seed in SEEDS:
            folder = old.FIT/f"short-joint-{seed}" if name=="clean" else FIT/f"{name}-{seed}"
            paths.append(folder/"complete.json")
            o.g.verify(paths[-1])
            path = folder/f"epoch-{EPOCHS}.pt"
            net,_,hist = restore(path,arm,seed)
            assert torch.load(path,weights_only=True)["norm"]==norm and len(hist)==EPOCHS
            models[name,seed] = net.eval()
    jobs = {r["id"]:dict(id=r["id"],cloud=r["cloud"],status=r["status"],origin=r["origin"],
                         weak=weak(r["base"]),cases={}) for r in data if r["split"]=="collision"}
    for case in CASES:
        rows = [change(r,case,True) if r["split"]=="collision" and r["status"]=="ok" else r for r in data]
        params = variants(rows,x,norm,models)
        for r,c in zip(data,params):
            if r["split"]=="collision" and (case=="native" or r["status"]=="ok"):
                jobs[r["id"]]["cases"][case] = c
    assert len(jobs)==105
    path = DEST/"choices.json"
    if path.exists():
        assert o.read(path)==jobs
    else:
        o.atomic(path,jobs)
    o.receipt(DEST/"locked.json",[DEST/"inputs.json",path,*paths])
    return list(jobs.values())


def one(job):
    k = job["id"]
    path = DEST/(k+".json")
    if path.exists():
        return o.read(path)
    x = track(job["cloud"],k)
    i = o.prefix(x)[0]
    start = x[i,:7]
    np.testing.assert_array_equal(start,job["origin"])
    targets = o.read(DATA/(k+".json"))["targets"]
    j = o.label(x,i,30)
    if j is not None:
        targets["30"] = x[j,:7].tolist()
    initial = o.elements(torch.tensor(start[1:])).numpy()
    net,weather = setup()
    rows = []
    for h,target in targets.items():
        dt = target[0]-start[0]
        env = o.inputs(net,o.context(weather,start,dt,"persistence"))[0] if h=="30" else environment(k)
        cache = {}
        for case,choices in job["cases"].items():
            if case!="native" and h!="3":
                continue
            for m,params in choices.items():
                shift,dp,area = p = tuple(params)
                if p not in cache:
                    y = initial.copy()
                    y[5] += shift/np.linalg.norm(start[1:4])
                    y[0] += dp
                    try:
                        z = integrate(y,0.,dt,60.,area,env,FIXED,False)[0]
                        cache[p] = o.rtn(o.cartesian(torch.tensor(z)).numpy(),np.array(target[1:7]))
                    except ArithmeticError:
                        cache[p] = None
                v = cache[p]
                row = dict(id=k,cloud=job["cloud"],status=job["status"],weak=job["weak"],
                           case=case,method=m,horizon=int(h),days=dt/o.DAY,shift=shift,dp=dp,area=area,
                           failed=int(v is None),km=o.g.FAIL_KM,radial=None,along=None,normal=None)
                if v is not None:
                    row.update(km=np.linalg.norm(v),radial=v[0],along=v[1],normal=v[2])
                rows.append(row)
    o.atomic(path,rows)
    return rows


def main():
    torch.set_num_threads(1)
    DEST.mkdir(exist_ok=True)
    paths = [p/(m+".json") for p in (DATA,FIT,PREV) for m in ("inputs","complete")]
    for path in paths:
        o.g.verify(path)
    o.receipt(DEST/"inputs.json",paths+[Path(__file__),Path("research/s13_score.py")])
    jobs = freeze()
    o.log("S14a2 native and perturbed predictions frozen before scoring.")
    prior = {(r["id"],int(r["horizon"]),r["method"]):r for r in o.load(PREV/"individual.csv")}
    scores = []
    with ProcessPoolExecutor(5) as pool:
        for i,(job,rows) in enumerate(zip(jobs,pool.map(one,jobs)),1):
            for r in rows:
                assert r["id"]==job["id"]
                if r["case"]=="native" and r["method"] in ("clean","base"):
                    m = "coupled" if r["method"]=="base" else "short-joint"
                    ref = prior[r["id"],r["horizon"],m]
                    assert r["failed"]==int(ref["failed"])
                    np.testing.assert_allclose(r["km"],float(ref["km"]),rtol=1e-9,atol=1e-6)
            scores.extend(rows)
            if i%25==0:
                o.log(f"S14a2 {i} collision checkpoints checked.")
    o.save_csv(DEST/"individual.csv",scores)
    o.receipt(DEST/"complete.json",[DEST/"locked.json",DEST/"individual.csv",
                                    *[DEST/(j["id"]+".json") for j in jobs]])
    o.log(f"S14a2 S13 controls replicated. {len(scores)} scores sealed.")


if __name__=="__main__":
    main()
