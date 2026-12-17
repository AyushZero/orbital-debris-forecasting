"""Exploratory only. Keep all primary H14 predictions intact."""
import numpy as np
from threadpoolctl import threadpool_limits
from research.h14_geometry import ROOT,observations,coords,radii,col,threshold,multipliers,read,load,seal,digest,log
from research.rolling_audit import measure
from research.catalogue_reference import save_csv
from pathlib import Path


def pooled(past):
    day=col(past,"day")
    x=radii(past)["bstar_ml"]
    ratios=col(past,"sgp4")/x
    geom=coords(past)
    oof=np.empty(len(x))
    for d in np.unique(day):
        sel=day==d
        oof[sel]=ratios[sel]/multipliers(geom[~sel],ratios[~sel],geom[sel])
    return float(np.clip(threshold(oof),1,1.25))


def feedback(rows,x):
    days=col(rows,"day")
    out=x.copy()
    level=0.
    pending=[]
    for day in np.unique(days):
        idx=days==day
        cutoff=min(col(rows,"origin")[idx])-5*86400
        while pending and pending[0][0]<=cutoff:
            _,mask=pending.pop(0)
            coverage=np.mean(col(rows,"sgp4")[mask]<=out[mask])
            level=np.clip(level+.9-coverage,0,np.log(1.25))
        out[idx]*=np.exp(level)
        pending.append((max(col(rows,"epoch")[idx]),idx))
    return out


def main():
    folder=ROOT/"exploratory"
    folder.mkdir(exist_ok=True)
    summary=[]
    windows=[]
    complete=read(ROOT/"complete.json")
    for g,h in complete["predictions"].items():
        path=ROOT/(g+"-predictions.csv")
        assert digest(path)==h
        rows=observations(g,2025)
        table=load(path)
        assert [(r["id"],r["day"]) for r in rows]==[(r["id"],r["day"]) for r in table]
        y=col(rows,"sgp4")
        x=col(table,"bstar_ml")
        days=col(rows,"day")
        methods=dict(primary=x,pooled=x*pooled(observations(g,2024)),feedback=feedback(rows,x))
        save_csv(folder/(g+".csv"),[dict(id=r["id"],day=r["day"],error=y[i],
            **{k:z[i] for k,z in methods.items()}) for i,r in enumerate(rows)])
        for name,z in methods.items():
            by_day=[]
            for d in np.unique(days):
                sel=days==d
                by_day.append(dict(group=g,method=name,day=d,factor=(z[sel]/x[sel])[0],**measure(y[sel],z[sel])))
            windows.extend(by_day)
            stats=measure(y,z)
            summary.append(dict(group=g,method=name,**stats,gap=abs(stats["coverage"]-.9),
                                minimum=min(r["coverage"] for r in by_day)))
    macro=[dict(method=m,**{key:np.mean([r[key] for r in summary if r["method"]==m])
           for key in ("coverage","gap","minimum","loss","median_km")}) for m in methods]
    for name,data in [("summary",summary),("windows",windows),("macro",macro)]:
        save_csv(folder/(name+".csv"),data)
    seal(folder/"receipt.json",dict(script=digest(Path(__file__)),primary=digest(ROOT/"complete.json"),
         outputs={p.name:digest(p) for p in folder.glob("*.csv")}))
    log("H14g exploratory sensitivity complete under results/h14-v1/exploratory.")


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
