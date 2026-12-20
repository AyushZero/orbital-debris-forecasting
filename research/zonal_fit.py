"""Validation-only frozen neural head on J2+J3+J4, and optional fresh training from cached prefixes."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from research.orbit_gravity import state, propagate
from research.free_orbit import ROOT, OUT, read, DAY, elements, atomic
from research.tail_fit import infer, load_models, fit_seed, SEEDS, FAIL, save_csv
from research.phase_windows import tangent
from research.full_train import digest,lock

DEST = OUT/"zonal"


def update(r):
    dst = DEST/(r["id"]+"-"+str(r["h"])+".json")
    if dst.exists():
        return read(dst)
    path = ROOT/"prepared"/(r["id"]+".json")
    rec = read(path)
    assert rec["split"]==r["split"] and r["split"] in ("train","validation")
    with np.load(path.with_suffix(".npz")) as a:
        env = (*[a[f"arr_{j}"] for j in range(4)],a["arr_4"].item())
    y = elements(torch.tensor(rec["start"],dtype=torch.double)).numpy()
    shift,dp,area = rec["base"]
    y[0] += dp
    y[5] += shift/np.linalg.norm(rec["start"][:3])
    try:
        z = state(propagate(y,r["days"]*DAY,area,env))/1000
        r = dict(r,p=z[:3].tolist(),u=tangent(z[:3],z[3:]).tolist())
    except ArithmeticError:
        r = dict(r,p=None,u=None)
    atomic(dst,r)
    return r


def score(rows,weights,name):
    good = [r for r in rows if r["p"] is not None]
    pred = iter(infer(load_models(weights),"own",good))
    scores = []
    for r in rows:
        e = np.linalg.norm(next(pred)-r["truth"]) if r["p"] is not None else FAIL
        scores.append(dict(id=r["id"],h=r["h"],km=e))
    save_csv(DEST/(name+".csv"),scores)
    for h in (7,30):
        a = np.array([r["km"] for r in scores if r["h"]==h])
        print(name,h,len(a),np.median(a),a.mean(),np.quantile(a,.9),sum(a==FAIL),flush=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train",action="store_true")
    parser.add_argument("--workers",type=int,default=4)
    args = parser.parse_args()
    torch.set_num_threads(1)
    DEST.mkdir(exist_ok=True)
    path = OUT/"numerical.json"
    lock(DEST/"inputs.json",{str(p):digest(p) for p in [path,Path(__file__),Path("research/orbit_gravity.py"),
                            Path("research/tail_fit.py"),OUT/"fits"/"own.json"]})
    data = read(path)
    assert all(r["split"] in ("train","validation") for r in data)
    val = [r for r in data if r["split"]=="validation"]
    train = [r for r in data if r["split"]=="train"]
    assert len(val)==569 and not {r["id"] for r in val}&{r["id"] for r in train}
    with ProcessPoolExecutor(args.workers) as pool:
        val = list(pool.map(update,val))
        score(val,read(OUT/"fits"/"own.json"),"frozen")
        if args.train:
            examples = []
            for i,row in enumerate(pool.map(update,train),1):
                if row["p"] is not None:
                    examples.append(row)
                if i%250==0:
                    print(i,len(train),flush=True)
            folder = DEST/"refit"
            folder.mkdir(exist_ok=True)
            weights = [fit_seed(examples,"own",s,folder) for s in SEEDS]
            lock(folder/"own.json",weights)
            score(val,weights,"refit")
