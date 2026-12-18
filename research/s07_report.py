"""Paired object resampling with unequal cloud counts."""
import sys
import numpy as np
from pathlib import Path
from research.s07_orbit import ROOT,load,save_csv,receipt,g,MASKS,data


def compare(groups,seed=707):
    rng = np.random.default_rng(seed)
    draws,points = [],[]
    for x in groups:
        idx = rng.integers(0,len(x),(10000,len(x)))
        draws.append(np.quantile(x[idx],[.5,.9],axis=1))
        points.append(np.quantile(x,[.5,.9],axis=0))
    samples = np.mean(draws,axis=0)
    point = np.mean(points,axis=0)
    return point,np.quantile(samples[:,:,1]-samples[:,:,0],[.025,.975],axis=1)


def report(folder,clouds):
    for name in ("inputs","complete"):
        g.verify(folder/(name+".json"))
    table = load(folder/"individual.csv")
    audit = load(folder/"audit.csv")
    summary,paired,strata = [],[],[]
    for h in ("7","30"):
        by = {(s["id"],s["method"]):s for s in table if s["horizon"]==h}
        assert len(by)==sum(s["horizon"]==h for s in table)
        groups = [[r["id"] for r in audit if r["cloud"]==c and (r["id"],"control") in by] for c in clouds]
        assert len(by)==sum(map(len,groups))*len(MASKS)
        if h=="30":
            assert len(audit)==sum(map(len,groups))
        if not all(groups):
            continue
        for m in MASKS:
            arrays = [np.array([[float(by[k,mode]["km"]) for mode in ("control",m)] for k in ids])
                      for ids in groups]
            point,bounds = compare(arrays)
            vals = np.vstack(arrays)
            for j,label in enumerate(("median","p90")):
                paired.append(dict(horizon=h,method=m,metric=label,delta=point[j,1]-point[j,0],
                                   lower=bounds[0,j],upper=bounds[1,j],wins=sum(vals[:,1]<vals[:,0]),
                                   ties=sum(vals[:,1]==vals[:,0]),losses=sum(vals[:,1]>vals[:,0])))
            for c,ids in [*zip(clouds,groups),("macro",sum(groups,[]))]:
                rows = [by[k,m] for k in ids]
                valid = [r for r in rows if r["failed"]=="0"]
                km = np.array([float(s["km"]) for s in rows])
                med,p90 = point[:,1] if c=="macro" else np.quantile(km,[.5,.9])
                summary.append(dict(horizon=h,cloud=c,method=m,n=len(rows),median=med,p90=p90,mean=km.mean(),
                                    failed=len(rows)-len(valid),extreme=sum(float(r["km"])>10000 for r in valid),
                                    along=np.median([abs(float(r["along"])) for r in valid]) if valid else None))
    for key,fn in (("all",lambda r:True),("low",lambda r:float(r["perigee"])<500),
                   ("high",lambda r:float(r["perigee"])>=500),("small",lambda r:float(r["area"])<=.02),
                   ("large",lambda r:float(r["area"])>.02)):
        sub = [r for r in audit if fn(r)]
        row = dict(group=key,n=len(sub),usable=sum(s["status"]=="ok" for s in sub))
        for col in ("curvature","forward_curvature","max_angle","projection_km","condition","correlation",
                    "fd_phase","fd_p","fd_area"):
            values = [abs(float(r[col])) for r in sub if r.get(col)]
            if values:
                row[col],row[col+"_p90"] = np.quantile(values,[.5,.9])
        for col in ("wrap","forward_wrap","forward_failed"):
            row[col] = sum(r.get(col)=="1" for r in sub)
        for m in MASKS:
            values = [float(by[r["id"],m]["km"]) for r in sub]
            if values:
                row[m],row[m+"_p90"] = np.quantile(values,[.5,.9])
        strata.append(row)
    for name,rows in (("summary",summary),("paired",paired),("strata",strata)):
        save_csv(folder/(name+".csv"),rows)
    receipt(folder/"report.json",[Path(__file__),folder/"complete.json",
                                   *[folder/(s+".csv") for s in ("paired","summary","strata")]])


if __name__=="__main__":
    report(ROOT/"orbit",data.EARLY)
