"""Thirty-day time-step sensitivity of frozen v2 and 4x forecasts."""
import hashlib
from pathlib import Path
import numpy as np
import torch
from debris.prepare import atomic, DAY, CLEAN
from debris.run import prefix, context, fingerprint
from debris.report import read
from research.area2_rollout import setup, track, propagate, label
from research.area2_report import index, ROOT
from research.transfer_data import root
from research.catalogue_reference import save_csv


@torch.no_grad()
def calculate(k,r,s):
    net,weather=setup()
    x=track(r["cloud"],k)
    i=prefix(x)[0]
    j=label(x,i,30)
    assert x[i,0]==float(r["origin"]) and x[j,0]==float(r["epoch"])==float(s["epoch"])
    dt=x[j,0]-x[i,0]
    env=context(weather,x[i],dt,"persistence")
    stops=[*range(DAY,int(dt),DAY),dt]
    rows=[]
    for method in ("ensemble","scalar"):
        out=dict(cloud=r["cloud"],id=k,method=method,epoch=r["epoch"],area=r[method])
        pos={}
        for step in (60,30,15):
            try:
                y=list(propagate(net,torch.tensor(x[i,1:7]),env,float(r[method]),stops,float(step)))[-1]
                pos[step]=y[:3].numpy()
                out[f"error_{step}_km"]=float(np.linalg.norm(pos[step]-x[j,1:4])/1000)
            except ArithmeticError:
                out[f"error_{step}_km"]=None
        assert abs(out["error_60_km"]-float(s[method]))<1.e-6
        for a,b in ((60,30),(30,15),(60,15)):
            out[f"distance_{a}_{b}_m"]=float(np.linalg.norm(pos[a]-pos[b])) if a in pos and b in pos else None
        rows.append(out)
    return rows


def main():
    folder=ROOT/"steps"
    folder.mkdir(exist_ok=True)
    est=index(ROOT/"estimates.csv")
    scores=index(ROOT/"evaluation/scores.csv")
    keys=[]
    for cloud in sorted({r["cloud"] for r in scores.values()}):
        keys.extend(sorted([k for k in scores if scores[k]["cloud"]==cloud],
                           key=lambda k:hashlib.sha256(k.encode()).digest())[:8])
    assert len(set(keys))==24
    paths=[Path(__file__),ROOT/"estimates.csv",ROOT/"evaluation/scores.csv",CLEAN/"weather.json",
           Path("research/area2_rollout.py"),Path("research/compiled_orbit.py"),
           *sorted(Path("debris").glob("*.py")),*[root(est[k]["cloud"])/"tracks"/(k+".npy") for k in keys]]
    cfg=dict(ids=keys,hash=fingerprint(paths))
    stamp=folder/"manifest.json"
    if stamp.exists() and read(stamp)!=cfg:
        raise ValueError("Changed step audit inputs")
    atomic(stamp,cfg)
    table=[]
    for k in keys:
        dest=folder/(k+".json")
        if not dest.exists():
            atomic(dest,calculate(k,est[k],scores[k]))
        rows=read(dest)
        assert [r["method"] for r in rows]==["ensemble","scalar"] and all(r["id"]==k for r in rows)
        table.extend(rows)
        print(k,len(table),flush=True)
    save_csv(folder/"scores.csv",table)
    valid=[r for r in table if all(v is not None for v in r.values())]
    changes=[]
    for k in keys:
        pair=[r for r in valid if r["id"]==k]
        if len(pair)==2:
            a,b=pair
            changes.append(int((a["error_60_km"]<b["error_60_km"])!=(a["error_15_km"]<b["error_15_km"])))
    stats=dict(trajectories=len(table),complete=len(valid),paired=len(changes),flipped=sum(changes))
    for key in ("distance_60_30_m","distance_30_15_m","distance_60_15_m"):
        stats[key]=dict(median=float(np.median([r[key] for r in valid])),maximum=max(r[key] for r in valid))
    atomic(folder/"complete.json",stats)
    print(stats)


if __name__=="__main__":
    main()
