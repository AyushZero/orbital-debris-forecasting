"""Exploratory S17 guarded seed checks against S13."""
from pathlib import Path
import numpy as np
from research.s17_report import DEST,ROOT,OUT,bootstrap,o


def main():
    folder = ROOT/"sensitivity"
    folder.mkdir(exist_ok=True)
    paths = [DEST/"complete.json",OUT/"complete.json"]
    for p in paths:
        o.g.verify(p)
    o.receipt(folder/"inputs.json",paths+[Path(__file__)])
    scores = o.load(DEST/"individual.csv")
    by = {(r["id"],int(r["horizon"]),r["method"]):float(r["km"]) for r in scores}
    rows = []
    for h in (1,3,7,30):
        panel = [r for r in scores if int(r["horizon"])==h and r["method"]=="s13"]
        idx = bootstrap(np.array([r["cloud"] for r in panel]))
        b = np.array([float(r["km"]) for r in panel])
        for m in ("MC","MC-12","MC-13","LC","LC-12","LC-13"):
            x = np.array([by[r["id"],h,m if r["status"]=="ok" else "coupled"] for r in panel])
            lo,hi = np.quantile(np.median(x[idx],1)-np.median(b[idx],1),[.025,.975])
            rows.append(dict(horizon=h,method=m,median=np.median(x),p90=np.quantile(x,.9),
                             delta=np.median(x)-np.median(b),lower=lo,upper=hi,
                             wins=sum(x<b),ties=sum(x==b),losses=sum(x>b)))
    o.save_csv(folder/"guarded.csv",rows)
    o.receipt(folder/"complete.json",[folder/"inputs.json",folder/"guarded.csv"])


if __name__=="__main__":
    main()
