"""Secondary exposure shrinkage, applied to both the selector and constant factor."""
from concurrent.futures import ProcessPoolExecutor
import sys
import numpy as np
from pathlib import Path
from debris.prepare import atomic
from debris.report import read
from debris.run import fingerprint
from research.area2_rollout import score_one,OUT
from research.tle_pool import records
from research.catalogue_reference import save_csv


def guarded(prior,loss,proposed):
    w=1/(1+(loss/100.)**2)
    return float(prior*np.exp(w*np.log(proposed/prior)))


def adjust(feat,proposals):
    loss=np.expm1(5*feat["context"][4])
    return {"guard_"+k:guarded(feat["prior"],loss,proposals[k]) for k in ("ensemble","scalar")}


def main(workers):
    folder=OUT/"guard"
    folder.mkdir(exist_ok=True)
    paths=[Path(__file__),OUT/"estimates.csv",OUT/"inputs.json",Path("research/area2_rollout.py"),
           Path("research/compiled_orbit.py")]
    tasks=[]
    for row in records(OUT/"estimates.csv"):
        if row["split"]!="evaluation":
            continue
        path=OUT/"features"/(row["id"]+".json")
        paths.append(path)
        areas=adjust(read(path),{k:float(row[k]) for k in ("ensemble","scalar")})
        tasks.append(("guard",{k:row[k] for k in ("id","cloud","epoch","origin")},areas))
    cfg=dict(n=len(tasks),hash=fingerprint(paths))
    if (folder/"manifest.json").exists() and read(folder/"manifest.json")!=cfg:
        raise ValueError("Changed inputs")
    atomic(folder/"manifest.json",cfg)
    result=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i,r in enumerate(pool.map(score_one,tasks),1):
            result.append(dict(id=r["id"],epoch=r["epoch"],**r["errors"]))
            if i%128==0:
                print("guard",i,flush=True)
    assert len(result)==806
    save_csv(folder/"scores.csv",result)
    atomic(folder/"complete.json",cfg)


if __name__=="__main__":
    main(int(sys.argv[1]) if len(sys.argv)>1 else 1)
