"""Extend the numerical audit to all NOAA-17 cases, reusing the initial eight."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import numpy as np
from research.area2_steps import ROOT, read, atomic, index, calculate, fingerprint, root, CLEAN, save_csv

DEST=ROOT/"noaa-steps"


def run(job):
    k,r,s=job
    path=DEST/(k+".json")
    old=ROOT/"steps"/path.name
    if old.exists():
        path=old
    if not path.exists():
        atomic(path,calculate(k,r,s))
    rows=read(path)
    assert all(a["id"]==k and a["cloud"]=="noaa17" and a["area"]==r[a["method"]]
               and abs(a["error_60_km"]-float(s[a["method"]]))<1e-6 for a in rows)
    return rows


def main(workers):
    DEST.mkdir(exist_ok=True)
    est=index(ROOT/"estimates.csv")
    scores=index(ROOT/"evaluation/scores.csv")
    jobs=[(k,est[k],r) for k,r in scores.items() if r["cloud"]=="noaa17"]
    assert len(jobs)==106 and read(ROOT/"steps/complete.json")["complete"]==48
    paths=[Path(__file__),ROOT/"steps/manifest.json",ROOT/"estimates.csv",ROOT/"evaluation/scores.csv",
           Path("research/area2_steps.py"),CLEAN/"weather.json",Path("research/area2_rollout.py"),
           Path("research/compiled_orbit.py"),*sorted(Path("debris").glob("*.py")),
           *[root("noaa17")/"tracks"/(k+".npy") for k,r,s in jobs]]
    cfg=dict(hash=fingerprint(paths))
    stamp=DEST/"manifest.json"
    if stamp.exists() and read(stamp)!=cfg:
        raise ValueError("Changed study inputs")
    atomic(stamp,cfg)
    table=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for rows in pool.map(run,jobs):
            assert [r["method"] for r in rows]==["ensemble","scalar"]
            table.extend(rows)
            if len(table)%32==0:
                print(len(table),flush=True)
    save_csv(DEST/"scores.csv",table)
    x=np.array([[r[f"error_{h}_km"] for h in (60,30,15)] for r in table],dtype=float).reshape(106,2,3)
    valid=x[np.isfinite(x).all((1,2))]
    wins=valid[:,0,:]<valid[:,1,:]
    med=np.median(valid,axis=0)
    result=dict(eligible=len(x),matched=len(valid),steps=[60,30,15],ensemble=med[0].tolist(),scalar=med[1].tolist(),
                delta=(med[0]-med[1]).tolist(),wins=wins.sum(0).tolist(),flips=int(sum(wins[:,0]!=wins[:,2])))
    atomic(DEST/"complete.json",result)
    print(result)


if __name__=="__main__":
    main(int(sys.argv[1]))

