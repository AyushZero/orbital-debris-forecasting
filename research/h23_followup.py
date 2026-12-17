"""Secondary taper selected on held folds before viewing external results."""
import sys
import numpy as np
from research.h23_report import ROOT,Path,load,verify,save_csv,seal,digest,score,aggregate,col,log,key
from research.h23_model import signals

DEST=ROOT/"followup"


def taper(x,revision,delta):
    protected=(revision>.25)&(delta>.25)
    return x*np.where(protected,1.,.95+.05*np.clip((x-4000)/4000,0,1))


def main(panel):
    DEST.mkdir(exist_ok=True)
    receipt=DEST/"inputs.json"
    if panel=="freeze":
        verify(ROOT/"report-folds/complete.json")
        paths=[Path(__file__),Path("H23_FOLLOWUP.md"),ROOT/"report-folds/complete.json",
               Path("research/h23_report.py"),ROOT/"inputs.json"]
        seal(receipt,{p.as_posix():digest(p) for p in paths})
        log("H23d.1 Sealed secondary taper before reading external results.")
        return
    verify(receipt)
    verify(ROOT/"inputs.json")
    verify(ROOT/"split.json")
    report=ROOT/("report-"+panel)/"complete.json"
    verify(report)
    dest=DEST/panel
    dest.mkdir(exist_ok=True)
    tables=dict(summary=[],windows=[],availability=[],predictions=[])
    for s in load(ROOT/"split.csv"):
        if (s["fold"]=="external")!=(panel=="external"):
            continue
        g=s["group"]
        path=ROOT/s["fold"]/g
        verify(path.with_suffix(".json"))
        rows=load(path.with_suffix(".csv"))
        feat=load(ROOT/"data"/(g+".csv"))
        assert list(map(key,rows))==list(map(key,feat))
        x=col(rows,"pool")
        revised=taper(x,signals(feat)["revision"],col(feat,"delta7"))
        for r,v in zip(rows,revised):
            r.update(taper=v,flat=.95*float(r["pool"]))
            tables["predictions"].append({k:r[k] for k in ("group","id","start","day","error","taper","flat")})
        score(rows,dict(group=g,pool=s["pool"],fold=s["fold"]),
              ("full","pool","flat","taper"),tables,int(s["members"]))
    aggregate(tables)
    paths=[receipt,report]
    for name,data in tables.items():
        p=dest/(name+".csv")
        save_csv(p,data)
        paths.append(p)
    seal(dest/"complete.json",{p.as_posix():digest(p) for p in paths})
    log(f"H23d.2 {panel} taper and flat comparison sealed.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["freeze"],["folds"],["external"]):
        raise ValueError("Use freeze, folds or external with assertions")
    main(sys.argv[1])
