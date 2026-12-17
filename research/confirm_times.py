"""Coverage without orbital propagation or outcomes."""
import csv,json
from collections import Counter,defaultdict
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
from research.confirm_inventory import ROOT,GROUPS,DAY,START,digest,seal,save

OLD=Path("results/adaptive-sgp4-v1")
DAYS=range(60,381,40)


def load(p):
    with p.open(newline="") as f:
        return list(csv.DictReader(f))


def main():
    cat={r["id"]:r for r in load(ROOT/"members.csv")}
    assert set(cat).isdisjoint(r["id"] for r in load(OLD/"features.csv"))
    last=max(float(r["epoch"]) for r in load(OLD/"calibration.csv"))
    sources=[Path(__file__),ROOT/"members.csv",Path("CONFIRM_PROTOCOL.md"),OLD/"calibration.csv",OLD/"features.csv"]
    tracks=defaultdict(dict)
    counts=Counter()
    for year in (2022,2023):
        path=ROOT/f"tle{year}.txt.csv"
        assert digest(path)==json.loads(path.with_suffix(".json").read_text())["table"]
        sources.append(path)
        with path.open(newline="") as f:
            for r in csv.DictReader(f):
                k=r["id"]
                info=cat[k]
                t=float(r["epoch"])
                assert info["group"]==r["group"] and START<=t<START+426*DAY
                if info["decay"] and t>=datetime.fromisoformat(info["decay"][:10]).replace(tzinfo=timezone.utc).timestamp()+DAY:
                    counts["after_decay"]+=1
                elif t in tracks[k]:
                    counts["duplicates"]+=1
                else:
                    tracks[k][t]=r
    seal(ROOT/"protocol.json",{p.as_posix():digest(p) for p in sources})
    summary=[]
    for g in GROUPS:
        dest=ROOT/g
        dest.mkdir(exist_ok=True)
        members=sorted(k for k in cat if cat[k]["group"]==g)
        rows=[tracks[k][t] for k in members for t in sorted(tracks[k])]
        save(dest/"elements.csv",rows)
        timing=[]
        for k in members:
            t=np.array(sorted(tracks[k]))
            for d in DAYS:
                cutoff=START+d*DAY
                i=int(np.searchsorted(t,cutoff,side="right"))-1
                item=dict(day=d,id=k,status="absent" if not len(t) else "stale",origin="",epoch="")
                timing.append(item)
                if i<0 or t[i]<cutoff-3*DAY: continue
                item.update(status="short",origin=t[i])
                assert t[i]>=last+5*DAY
                if i<2 or t[i-2]<t[i]-14*DAY: continue
                j=np.argmin(abs(t-t[i]-30*DAY))
                item.update(status="missing")
                if abs(t[j]-t[i]-30*DAY)<=DAY:
                    item.update(status="matched",epoch=t[j])
        save(dest/"timing.csv",timing)
        matches=[r for r in timing if r["status"]=="matched"]
        ids=len({r["id"] for r in matches})
        windows=sum(n>=20 for n in Counter(r["day"] for r in matches).values())
        row=dict(group=g,members=len(members),records=len(rows),ids=ids,windows=windows,matched=len(matches),
                 passes=ids>=50 and windows>=6,min_gap_days=(min(r["origin"] for r in matches)-last)/DAY)
        seal(dest/"coverage.json",dict(**row,elements=digest(dest/"elements.csv"),timing=digest(dest/"timing.csv")))
        print(row,flush=True)
        summary.append(row)
    save(ROOT/"coverage.csv",summary)
    seal(ROOT/"prepared.json",dict(counts=dict(counts),coverage=digest(ROOT/"coverage.csv")))


if __name__=="__main__":
    main()
