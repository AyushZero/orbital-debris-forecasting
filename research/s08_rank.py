"""Quantify matched-label depletion from reusing a deterministic ID order."""
from pathlib import Path
from research.s08_run import (ROOT,DEST,EVENT,EVENT_START,EARLY,load,read,data,rank,
                              DAY,utc,receipt,save_csv,exclusions,log)
from research.s07_freeze import track
from research.s07_orbit import prefix,label


def main():
    folder = ROOT/"rank"
    folder.mkdir(exist_ok=True)
    blocked,files = exclusions()
    files.extend([Path(__file__),Path("research/s08_run.py"),data.CLEAN/"index.json",DEST/"complete.json"])
    summary,rows = [],[]
    for c in (*EARLY,EVENT):
        if c==EVENT:
            parent = [p.stem for p in (DEST/"tracks").glob("*.npy")]
            end,panel = EVENT_START+120*DAY,"transfer"
        else:
            parent = [k for k,v in read(data.CLEAN/"index.json").items() if v==c]
            end,panel = utc("2011-01-01"),"collision"
        selected = ROOT/panel/"prefixes.csv"
        files.append(selected)
        ids = [r["id"] for r in load(selected) if r["cloud"]==c]
        cutoff = max(map(rank,ids))
        group = []
        for k in sorted(parent,key=rank):
            x = track(c,k)
            p = prefix(x)
            if p is None or x[p[0],0]+31*DAY>=end:
                continue
            files.append((DEST/"tracks" if c==EVENT else data.CLEAN)/(k+".npy"))
            group.append(dict(id=k,cloud=c,position=len(group)+1,leading=int(rank(k)<=cutoff),
                              blocked=int(k in blocked),matched=int(label(x,p[0],30) is not None)))
        assert [r["id"] for r in group if r["leading"] and not r["blocked"]]==ids
        rows.extend(group)
        for subset in ("leading","all"):
            bunch = [r for r in group if subset=="all" or r["leading"]]
            allowed = [r for r in bunch if not r["blocked"]]
            summary.append(dict(cloud=c,subset=subset,total=len(bunch),matched=sum(r["matched"] for r in bunch),
                                remaining=len(allowed),remaining_matches=sum(r["matched"] for r in allowed)))
    save_csv(folder/"coverage.csv",summary)
    save_csv(folder/"ranks.csv",rows)
    receipt(folder/"complete.json",[*files,folder/"coverage.csv",folder/"ranks.csv"])
    log("S08c3 verified original rank and match depletion in three clouds.")


if __name__=="__main__":
    main()
