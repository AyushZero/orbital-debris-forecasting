"""Exploratory halfway point between the prespecified pool and the fold-derived taper."""
import sys
from research.h23_followup import (ROOT,Path,load,verify,save_csv,seal,digest,score,aggregate,log,key,DEST)

HALF=ROOT/"half"


def main(panel):
    HALF.mkdir(exist_ok=True)
    if panel=="freeze":
        paths=[Path(__file__),DEST/"inputs.json",DEST/"folds/complete.json"]
        seal(HALF/"inputs.json",{p.as_posix():digest(p) for p in paths})
        log("H23d.4 Locked 50% taper sensitivity before reading external scores.")
        return
    verify(HALF/"inputs.json")
    verify(DEST/panel/"complete.json")
    dest=HALF/panel
    dest.mkdir(exist_ok=True)
    tables=dict(summary=[],windows=[],availability=[],predictions=[])
    values={key(r):float(r["taper"]) for r in load(DEST/panel/"predictions.csv")}
    for s in load(ROOT/"split.csv"):
        if (s["fold"]=="external")!=(panel=="external"):
            continue
        g=s["group"]
        path=ROOT/s["fold"]/g
        verify(path.with_suffix(".json"))
        rows=load(path.with_suffix(".csv"))
        for r in rows:
            r["half"]=(float(r["pool"])+values.pop(key(r)))/2
            tables["predictions"].append({k:r[k] for k in ("group","id","start","day","half")})
        score(rows,dict(group=g,pool=s["pool"],fold=s["fold"]),
              ("full","half"),tables,int(s["members"]))
    assert not values
    aggregate(tables)
    paths=[HALF/"inputs.json",DEST/panel/"complete.json"]
    for name,data in tables.items():
        p=dest/(name+".csv")
        save_csv(p,data)
        paths.append(p)
    seal(dest/"complete.json",{p.as_posix():digest(p) for p in paths})
    log(f"H23d.5 {panel} halfway sensitivity saved.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["freeze"],["folds"],["external"]):
        raise ValueError("Use freeze, folds or external with assertions")
    main(sys.argv[1])
