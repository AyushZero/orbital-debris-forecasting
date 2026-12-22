"""Factorial comparisons, including predictive energy corrected for sample count."""
import json
import numpy as np
from research.cloud_cal_audit import (H,BASE,OUT,FOLDS,load,shape,errors,summary,save_csv,energy,PENALTY)


def adjusted(y,q):
    # Fair energy score sensitivity. Draws share trained networks, so this
    # is not an iid guarantee. Retain the empirical score separately.
    cost = np.where(y[:,:,6].astype(bool),np.linalg.norm(y[:,:,:3]-q[None,:,:3],axis=2),PENALTY).mean(0)
    return (len(y)*energy(y,q)-cost)/(len(y)-1)


def run():
    metrics,shapes,scores = [],[],[]
    for panel in ("original","sync"):
        rows = {r["id"]:r for r in json.loads((BASE/f"{panel}.json").read_text())}
        for h in H:
            ids,q,states,draws,seeds = load(panel,h)
            labels = np.array([rows[k]["cloud"] for k in ids])
            for name in ("constant","external"):
                states[name] = np.zeros_like(states["calibrated"])
            seen = np.zeros(len(ids),int)
            for fold in FOLDS:
                with np.load(OUT/f"factor_{panel}_{fold}_{h}.npz") as data:
                    np.add.at(seen,data["index"],1)
                    for name in ("constant","external"):
                        states[name][data["index"]] = data[name]
            assert (seen==1).all()
            methods = ("constant","external","anchored","calibrated","sgp4","fixed","hybrid","blend")
            result = {k:errors(y[:,:3],y[:,3:6],y[:,6].astype(bool),q[:,:3],q[:,3:6])
                      for k,y in states.items() if k in methods}
            common = np.logical_and.reduce([~v["failed"] for v in result.values()])
            for cloud in ["all",*sorted(set(labels))]:
                key = dict(panel=panel,h=h,cloud=cloud)
                idx = np.ones(len(ids),bool) if cloud=="all" else labels==cloud
                for name in methods:
                    metrics.append(dict(**key,model=name,**summary(result[name],result["sgp4"]["km"],idx)))
                    if panel=="sync" and cloud!="all":
                        sel = idx & common
                        shapes.append(dict(**key,model=name,n=sel.sum(),**shape(states[name][sel],q[sel])))
            for name,y in (("hybrid",seeds),("calibrated",draws)):
                scores.append(dict(panel=panel,h=h,model=name,adjusted=adjusted(y,q).mean(),
                    five_draw=np.mean([energy(b,q).mean() for b in np.split(y,len(y)//5)])))
    save_csv(OUT/"factor_trajectory.csv",metrics)
    save_csv(OUT/"factor_geometry.csv",shapes)
    save_csv(OUT/"energy_check.csv",scores)


if __name__=="__main__":
    run()
