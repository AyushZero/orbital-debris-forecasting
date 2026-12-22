"""Matched forecast, synchronized geometry and failure accounting."""
import csv
import numpy as np
from research.cloud_joint_env import OUT,BASE
from research.cloud_panel import WINDOWS,save_csv
from research.cloud_benchmark import errors,summary,geometry


def audit(panel,folder=OUT,*,intervals_enabled=True):
    with (OUT/f"{panel}_controls.csv").open() as f:
        clouds = {r["id"]:r["cloud"] for r in csv.DictReader(f)}
    totals,rows,shapes,intervals = [],[],[],[]
    rng = np.random.default_rng(707)
    for h in WINDOWS:
        filename = f"{panel}_{h}d.npz"
        with np.load(BASE/filename) as base,np.load(folder/filename) as run:
            assert np.array_equal(run["ids"],base["ids"]) and np.array_equal(run["times"],base["times"])
            ids = run["ids"]
            labels = np.array([clouds[k] for k in ids])
            q,w = base["reference"][:,:3],base["reference"][:,3:]
            states = {k:run[k] for k in run.files if k not in ("ids","times")}
        data = {k:errors(y[:,:3],y[:,3:6],y[:,6].astype(bool),q,w) for k,y in states.items()}
        assert all(np.isfinite(e["km"]).all() for e in data.values())
        for i,key in enumerate(ids):
            rows.append(dict(h=h,id=key,cloud=labels[i],**{k:e["km"][i] for k,e in data.items()},
                             **{k+"_failed":int(e["failed"][i]) for k,e in data.items()}))
        for cloud in ["all","both2009",*sorted(set(labels))]:
            parents = sorted(set(labels)) if cloud=="all" else (
                ["iridium","cosmos2251"] if cloud=="both2009" else [cloud])
            idx = np.isin(labels,parents)
            for name,e in data.items():
                stats = summary(e,data["sgp4"]["km"],idx)
                totals.append(dict(h=h,cloud=cloud,model=name,**stats,
                    wins_encoder=int((e["km"][idx]<data["encoder"]["km"][idx]).sum()),
                    recovered=int((idx & data["encoder"]["failed"] & ~e["failed"]).sum()),
                    new_exits=int((idx & ~data["encoder"]["failed"] & e["failed"]).sum())))
            if panel=="sync" and cloud!="all":
                for cohort,names in [("current",["sgp4","adaptive","joint","weather_fix"]),
                                      ("original",["sgp4","encoder","adaptive","joint","weather_fix"])]:
                    good = idx & np.logical_and.reduce([~data[k]["failed"] for k in names])
                    for name in names:
                        shapes.append(dict(h=h,cloud=cloud,model=name,cohort=cohort,
                            available=idx.sum(),matched=good.sum(),**geometry(states[name][good,:3],q[good])))
            if intervals_enabled and h in (30,90,180) and cloud in ("all","fengyun","both2009","cosmos1408"):
                names = ["joint","sgp4","adaptive","encoder","weather_fix","no_density","fixed_tau","persistence"]
                a = np.stack([data[k]["km"] for k in names],1)
                groups = [np.where(labels==c)[0] for c in parents]
                draws = []
                for _ in range(20):
                    sample = np.column_stack([rng.choice(g,(100,len(g))) for g in groups])
                    draws.append(np.median(a[sample],axis=1))
                draws = np.vstack(draws)
                for j,name in enumerate(names[1:],1):
                    low,high = np.percentile(draws[:,0]-draws[:,j],[2.5,97.5])
                    intervals.append(dict(h=h,cloud=cloud,control=name,n=int(idx.sum()),
                        delta=np.median(a[idx,0])-np.median(a[idx,j]),low=low,high=high,
                        wins=int((a[idx,0]<a[idx,j]).sum())))
    for suffix,items in [("summary",totals),("scores",rows),("geometry",shapes),("paired",intervals)]:
        if items:
            save_csv(folder/f"{panel}_{suffix}.csv",items)


if __name__=="__main__":
    for panel in ("sync","original"):
        audit(panel)
