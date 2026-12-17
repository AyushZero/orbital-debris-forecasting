"""Historical replication input archive and checkpointed features."""
from unittest.mock import patch
import sys
import numpy as np
from research.h24_data import (ROOT,OLD,GROUPS,TRAIN,STARTS,verify,Path,read,load,digest,seal,
      save_csv,h12,source,log,timed,Satrec,DAY,nearest,prefix)

DEST=ROOT/"backtest"


def freeze():
    DEST.mkdir(exist_ok=True)
    verify(ROOT/"inputs.json")
    split=load(OLD/"split.csv")
    paths=[Path(__file__),Path("H24_BACKTEST.md"),ROOT/"inputs.json",Path("research/h12.py"),
           Path("research/h24_stats.py"),Path("research/h24_report.py")]
    members=[]
    for s in split:
        if s["group"] in GROUPS:
            p=source(s["pool"])/"members.csv"
            members.extend(r for r in load(p) if r["group"]==s["group"])
            paths.append(p)
    assert len(members)==len({r["id"] for r in members})
    save_csv(DEST/"members.csv",members)
    paths.append(DEST/"members.csv")
    seal(DEST/"inputs.json",{p.as_posix():digest(p) for p in paths})
    log(f"H24f.1 Locked 2022 to 2023 backtest for {len(members)} listed members.")


def rows_for(track,g,k,year):
    train=year==2022
    starts=TRAIN if train else STARTS[:4]
    times=np.array(sorted(track))
    if not len(times):
        return
    sats=[Satrec.twoline2rv(*track[t][:2]) for t in times]
    for start in starts:
        for r in timed(track,g,k,start,year):
            if (train and r["day"]>325) or r["ecc"]<=.1:
                continue
            t=r["origin"]
            i=np.searchsorted(times,t,side="right")
            assert times[i-1]==t
            r.update(prefix(times[:i],sats[:i]))
            r.update(epoch=times[nearest(times,t+30*DAY,DAY)],start=start)
            yield r


def main(year):
    verify(DEST/"inputs.json")
    folder=DEST/str(year)
    with patch.object(h12,"OUT",DEST):
        h12.extract(year)
        tracks=h12.tracks(year)
    log(f"H24f {year} verified {read(folder/'extract.json')['kept']} archived elements.")
    members=load(DEST/"members.csv")
    for g in GROUPS:
        receipt=folder/(g+".json")
        if receipt.exists():
            verify(receipt)
            continue
        ids=[r["id"] for r in members if r["group"]==g]
        rows=[r for k in ids for r in rows_for(tracks[k],g,k,year)]
        if not rows:
            raise ValueError(f"No usable rows for {g} in {year}")
        assert len({(r["id"],r["day"]) for r in rows})==len(rows)
        p=folder/(g+".csv")
        save_csv(p,rows)
        seal(receipt,{f.as_posix():digest(f) for f in [p,folder/"elements.csv",folder/"sources.json"]})
        log(f"H24f {year} {g} archived {len(rows)} rows.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["freeze"],["2022"],["2023"]):
        raise ValueError("Specify freeze, 2022 or 2023")
    freeze() if sys.argv[1]=="freeze" else main(int(sys.argv[1]))
