"""Endpoint diagnostics are isolated from forecast features."""
from collections import Counter,defaultdict
from unittest.mock import patch
import numpy as np
from research.h24_audit import (ROOT as OLD,OLD as H23,Path,GROUPS,source,h12,load,read,verify,seal,
                                save_csv,digest,log,rtn,predict,Satrec,DAY)
from research.h24_data import STARTS
from research.h22_audit import key
from research.h18 import col

ROOT=Path("results/h25-v1")
FOCUS=("centaur14","amc14")
SPLIT={s["group"]:s["pool"] for s in load(H23/"split.csv") if s["group"] in GROUPS}


def directory(y):
    return OLD/"backtest" if y<2024 else OLD


def raw(y,g):
    return directory(y) if y<2024 else source(SPLIT[g])


def predictions(y):
    p=OLD/"scores" if y==2025 else OLD/"backtest/scores-2023"
    verify(p/"complete.json")
    return {key(r):dict(r,scaled=r.get("scaled",r.get("cal_enhanced"))) for r in load(p/"predictions.csv")}


def geometry(track,t,u):
    s,y=[Satrec.twoline2rv(*track[v][:2]) for v in (t,u)]
    ref=predict(s,y)
    truth=predict(y,y)
    r,a,n=rtn(ref,truth)
    v=ref[3:]
    chord=truth[:3]-ref[:3]
    code,p,w=s.sgp4(s.jdsatepoch+30,s.jdsatepochF)
    return dict(error=np.linalg.norm(chord),radial=r,along=a,normal=n,
        speed=np.linalg.norm(v),nominal_speed=np.linalg.norm(w) if not code else np.nan,
        offset_hours=(u-t-30*DAY)/3600,velocity_fraction=abs(chord@v)/(np.linalg.norm(v)*max(np.linalg.norm(chord),1e-9)))


def main():
    ROOT.mkdir(exist_ok=True)
    paths=[Path(__file__),OLD/"complete.json",H23/"split.json"]
    for p in paths[1:]:
        verify(p)
    detail,windows,objects=[],[],[]
    for year in (2025,2023):
        refs=predictions(year)
        for g in GROUPS:
            src=raw(year,g)
            members=[r for r in load(src/"members.csv") if r["group"]==g]
            starts=STARTS if year==2025 else STARTS[:4]
            days=sorted(s+j for s in starts for j in range(0,320,40))
            with patch.object(h12,"OUT",src),patch.object(h12,"DAYS",days):
                tracks=h12.tracks(year)
                timing=h12.timing(year,members,tracks)
            p=directory(year)/str(year)/(g+".csv")
            verify(p.with_suffix(".json"))
            paths.extend([p,src/str(year)/"elements.csv"])
            indexed=defaultdict(list)
            for r in load(p):
                k=key(r)
                ref=refs.pop(k)
                x=float(ref["scaled"])
                y=float(r["error"])
                assert abs(y-float(ref["error"]))<1e-7
                item=dict(year=year,group=g,id=r["id"],day=int(r["day"]),start=int(r["start"]),
                          radius=x,covered=int(y<=x),ratio=y/x,error=y,loss=max(.9*(y-x),.1*(x-y)))
                if g in FOCUS:
                    vals=geometry(tracks[r["id"]],float(r["origin"]),float(r["epoch"]))
                    assert abs(vals["error"]-y)<1e-7
                    vals.update({a:float(r[a]) for a in ("age","ecc","perigee","gap","updates",
                        "n30","med30","err30","rev28","disagreement","upper","period","bstar")})
                    detail.append({**item,**vals})
                indexed[int(r["day"])].append(item)
            status=Counter((r["day"],r["status"]) for r in timing)
            for d in days:
                b=indexed[d]
                counts={s:status[d,s] for s in ("absent","stale","short","missing","matched")}
                assert len(b)<=counts["matched"] and sum(counts.values())==len(members)
                n=len(b)
                hits=sum(r["covered"] for r in b)
                eligible=counts["matched"]+counts["missing"]
                windows.append(dict(year=year,group=g,start=next(s for s in starts if d in range(s,s+320,40)),day=d,
                    **counts,n=n,unscored=counts["matched"]-n,eligible=eligible,hits=hits,
                    coverage=hits/n if n else "",lower=hits/eligible if eligible else "",
                    upper=(hits+eligible-n)/eligible if eligible else ""))
            for k in sorted({r["id"] for b in indexed.values() for r in b}):
                b=[r for batch in indexed.values() for r in batch if r["id"]==k]
                objects.append(dict(year=year,group=g,id=k,n=len(b),miss=sum(1-v["covered"] for v in b),
                                    total_loss=sum(v["loss"] for v in b)))
        assert not refs
        log(f"H25b {year} matched identities, timing and focus-group residuals verified.")
    for name,data in (("geometry",detail),("availability",windows),("objects",objects)):
        p=ROOT/(name+".csv")
        save_csv(p,data)
        paths.append(p)
    seal(ROOT/"audit.json",{p.as_posix():digest(p) for p in paths})


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
