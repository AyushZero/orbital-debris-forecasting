"""H10 exploratory past-period recalibration of SGP4 discrepancy radii."""
import numpy as np
from pathlib import Path
from research.calendar_report import NAMES,OUT,load,col,DAY,measure,save,seal,digest
from research.confirm_eval import ROOT,threshold

DEST=OUT/"prior-period"


def calibration(past,start):
    gap=(start-max(col(past,"epoch")))/DAY
    if gap<5: raise ValueError("Label embargo")
    y=col(past,"sgp4")
    x=col(past,"sgp4_frozen")
    return dict(n=len(past),gap_days=gap,constant=threshold(y),factor=threshold(y/x))


def main():
    DEST.mkdir(exist_ok=True)
    summary=[]
    windows=[]
    for y in (2024,2025):
        for g in NAMES:
            old=(ROOT/g/"evaluation" if y==2024 else OUT/str(y-1)/g)/"predictions.csv"
            new=OUT/str(y)/g/"predictions.csv"
            past,rows=load(old),load(new)
            params=calibration(past,min(col(rows,"origin")))
            seal(DEST/f"{g}-{y}.json",dict(**params,source=digest(old),test=digest(new),code=digest(Path(__file__))))
            known={r["id"] for r in past}
            seen=np.array([r["id"] in known for r in rows])
            days=col(rows,"day").astype(int)
            base=col(rows,"sgp4_frozen")
            error=col(rows,"sgp4")
            estimates=dict(original=base,local_constant=np.full(len(rows),params["constant"]),
                           adjusted=base*params["factor"])
            for m,x in estimates.items():
                for tag,idx in (("all",np.ones(len(rows),dtype=bool)),("absent_prior",~seen)):
                    summary.append(dict(year=y,group=g,method=m,scope=tag,ids=len({r["id"] for r,b in zip(rows,idx) if b}),
                        **(measure(error[idx],x[idx]) if idx.any() else dict(n=0,coverage="",median_km="",loss=""))))
                for d in np.unique(days):
                    idx=days==d
                    windows.append(dict(year=y,group=g,day=d,method=m,**measure(error[idx],x[idx])))
    save(DEST/"summary.csv",summary)
    save(DEST/"windows.csv",windows)
    seal(DEST/"complete.json",{name:digest(DEST/name) for name in ("summary.csv","windows.csv")})


if __name__=="__main__":
    main()
