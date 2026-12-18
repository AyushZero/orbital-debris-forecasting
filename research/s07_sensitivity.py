"""Exploratory comparator and shared-origin-week checks after locked analysis."""
import numpy as np
from pathlib import Path
from research.s07_report import compare
from research.s07_orbit import ROOT,data,g,load,save_csv,receipt,DAY
from research.s07_reserve import EVENT


def week_interval(x,times):
    # Monday 00 UTC blocks. Different blocks can share forecast days.
    weeks = (times//DAY+3)//7
    parts = [x[weeks==w] for w in np.unique(weeks)]
    rng = np.random.default_rng(708)
    values = []
    for idx in rng.integers(0,len(parts),(10000,len(parts))):
        sample = np.vstack([parts[i] for i in idx])
        values.append(np.median(sample[:,1])-np.median(sample[:,0]))
    return len(parts),np.quantile(values,[.025,.975])


def main():
    folder = ROOT/"sensitivity"
    folder.mkdir(exist_ok=True)
    files = [Path(__file__),Path("research/s07_report.py")]
    rows,areas = [],[]
    for panel,clouds in (("early",data.EARLY),("transfer",(EVENT,))):
        dest = ROOT/panel
        for kind in ("report","complete"):
            g.verify(dest/(kind+".json"))
            files.append(dest/(kind+".json"))
        audit = load(dest/"audit.csv")
        scores = load(dest/"individual.csv")
        by = {(s["id"],s["method"]):s for s in scores if s["horizon"]=="30"}
        for method in ("control","coupled","guarded","area"):
            ratios = np.array([float(by[r["id"],method]["area"]) for r in audit])
            base = np.array([float(r["area"]) for r in audit])
            areas.append(dict(panel=panel,method=method,median=np.median(ratios),
                              reduced=sum(ratios<base-1e-10),raised=sum(ratios>base+1e-10),
                              upper=sum(np.isclose(ratios,.2)),lower=sum(np.isclose(ratios,.002))))
        for m,ref in (("guarded","fixed"),("coupled","fixed"),("coupled","area"),
                      ("guarded","coupled"),("guarded","control")):
            xs = [np.array([[float(by[r["id"],key]["km"]) for key in (ref,m)]
                            for r in audit if r["cloud"]==c]) for c in clouds]
            point,ci = compare(xs)
            x = np.vstack(xs)
            row = dict(panel=panel,method=m,ref=ref,delta=point[0,1]-point[0,0],lower=ci[0,0],
                       upper=ci[1,0],wins=sum(x[:,1]<x[:,0]),losses=sum(x[:,1]>x[:,0]))
            if panel=="transfer":
                n,b = week_interval(x,np.array([float(r["origin"]) for r in audit]))
                row.update(weeks=n,week_lower=b[0],week_upper=b[1])
            rows.append(row)
    for name,items in (("pairs",rows),("area",areas)):
        path = folder/(name+".csv")
        save_csv(path,items)
        files.append(path)
    receipt(folder/"complete.json",files)


if __name__=="__main__":
    main()
