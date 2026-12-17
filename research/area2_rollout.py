"""Evaluate the fixed training grid and the separately frozen test-time estimates."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import sys
import numpy as np
import torch
from debris.prepare import atomic,CLEAN,DAY
from debris.run import prefix,context,fingerprint
from debris.model import Hybrid
from debris.report import read
from research.compiled_orbit import propagate
from research.area2_data import OUT,track,FACTORS
from research.tle_pool import records
from research.transfer_data import root,EVENTS
from research.catalogue_reference import label,save_csv


@lru_cache(maxsize=1)
def setup():
    torch.set_num_threads(1)
    return Hybrid("fixed").eval(),{int(k):v for k,v in read(CLEAN/"weather.json").items()}


def grid(prior):
    return np.clip(prior*FACTORS,.002,.2)


@torch.no_grad()
def score_one(item):
    mode,row,areas=item
    dest=OUT/mode/(row["id"]+".json")
    if dest.exists():
        saved=read(dest)
        assert saved["areas"]==areas and saved["id"]==row["id"]
        return saved
    model,weather=setup()
    x=track(row["cloud"],row["id"])
    i=prefix(x)[0]
    j=label(x,i,30)
    assert x[j,0]==float(row["epoch"]) and x[i,0]==float(row["origin"])
    dt=x[j,0]-x[i,0]
    env=context(weather,x[i],dt,"persistence")
    stops=[*range(DAY,int(dt),DAY),dt]
    errs={}
    for area in set(areas.values()):
        try:
            p=list(propagate(model,torch.tensor(x[i,1:7]),env,area,stops,60.))[-1]
            errs[area]=float(np.linalg.norm(p[:3].numpy()-x[j,1:4])/1000)
        except ArithmeticError:
            errs[area]=None
    result=dict(**row,areas=areas,errors={k:errs[v] for k,v in areas.items()})
    atomic(dest,result)
    return result


def main(mode,workers):
    assert mode in ("grid","evaluation")
    assert read(OUT/"features-complete.json")==dict(fit=240,validation=48,evaluation=806)
    folder=OUT/mode
    folder.mkdir(exist_ok=True)
    jobs=[]
    sources=[Path(__file__),Path("research/compiled_orbit.py"),OUT/"inputs.json",OUT/"selection.csv"]
    if mode=="evaluation":
        sources.extend([OUT/"estimates.csv",OUT/"fit-complete.json"])
        predictions={r["id"]:r for r in records(OUT/"estimates.csv")}
    for row in records(OUT/"selection.csv"):
        if (row["split"]=="evaluation")!=(mode=="evaluation"):
            continue
        k=row["id"]
        path=OUT/"features"/(k+".json")
        sources.append(path)
        prior=read(path)["prior"]
        if mode=="grid":
            areas={str(i):float(a) for i,a in enumerate(grid(prior))}
        else:
            pred=predictions[k]
            areas={key:float(pred[key]) for key in ("ensemble","scalar","shared")}
            areas["prior"]=prior
        jobs.append((mode,row,areas))
    cfg=dict(hash=fingerprint(sources),n=len(jobs))
    stamp=folder/"manifest.json"
    if stamp.exists() and read(stamp)!=cfg:
        raise ValueError("Unexpected rollout inputs")
    atomic(stamp,cfg)
    table=[]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i,r in enumerate(pool.map(score_one,jobs),1):
            table.append(dict(id=r["id"],split=r["split"],cloud=r["cloud"],epoch=r["epoch"],**r["errors"]))
            if i%64==0:
                print(mode,i,len(jobs),flush=True)
    if mode=="evaluation":
        old={r["id"]:r for e in EVENTS for r in records(root(e)/"frozen/scores.csv") if r["days"]=="30"}
        for r in table:
            ref=old[r["id"]]
            assert r["epoch"]==ref["epoch"]
            assert abs(float(ref["energy_km"])-r["prior"])<.1
            r.update({k:float(ref[k+"_km"]) for k in ("fixed","encoder","joint","sgp4")})
    save_csv(folder/"scores.csv",table)
    atomic(folder/"complete.json",cfg)


if __name__=="__main__":
    main(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 1)
