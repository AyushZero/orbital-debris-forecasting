"""Verify transfer receipts, recompute raw TEME errors and budget counts."""
from pathlib import Path
import sys
import numpy as np
from sgp4.api import Satrec
from research.confirm_times import ROOT,OLD,DAY,load,digest,seal,save,DAYS
from research.confirm_eval import PRIMARY,read,col


def check(g):
    src=ROOT/g
    folder=src/"evaluation"
    for k,v in read(folder/"manifest.json").items():
        assert digest(Path(k))==v
    receipt=read(folder/"complete.json")
    for k,v in receipt["hashes"].items():
        assert digest(folder/(k+".csv"))==v
    allrows=load(folder/"predictions.csv")
    assert len(allrows)==receipt["n"]==len({(r["day"],r["id"]) for r in allrows})
    assert receipt["ids"]==len({r["id"] for r in allrows})
    needed={(r["id"],r[field]) for r in allrows for field in ("origin","epoch")}
    sats={(r["id"],r["epoch"]):Satrec.twoline2rv(r["one"],r["two"]) for r in load(src/"elements.csv")
          if (r["id"],r["epoch"]) in needed}
    assert sats.keys()==needed
    for r in allrows:
        s,t=[sats[r["id"],r[field]] for field in ("origin","epoch")]
        assert s.satnum==t.satnum==int(r["id"])
        a,p,_=s.sgp4(t.jdsatepoch,t.jdsatepochF)
        b,q,_=t.sgp4(t.jdsatepoch,t.jdsatepochF)
        assert not a and not b and abs(np.linalg.norm(np.subtract(p,q))-float(r["sgp4"]))<1e-7
        assert r["adaptive"]==r[r["choice"]]
    ranks=load(folder/"ranking.csv")
    coverage=load(folder/"coverage.csv")
    threshold=max(col(load(OLD/"calibration.csv"),"epoch"))
    for d in DAYS:
        path=folder/str(d)
        issued=load(path/"issued.csv")
        scores=load(path/"scores.csv")
        assert scores==[r for r in allrows if int(r["day"])==d]
        assert threshold+5*DAY<=min(col(issued,"origin"))
        threshold=max(col(scores,"epoch"))
        c,=[r for r in coverage if int(r["day"])==d]
        assert sum(int(c[k]) for k in ("short","absent","stale","missing","invalid","scored"))==int(c["members"])
        assert int(c["issued"])+int(c["abstained"])==sum(int(c[k]) for k in ("missing","invalid","scored"))
        ids={r["id"] for r in issued}
        known={r["id"]:float(r["sgp4"]) for r in scores if r["id"] in ids}
        worst=set(sorted(known,key=known.get,reverse=True)[:(len(known)+9)//10])
        for r in ranks:
            if r["day"]!=str(d): continue
            m=r["method"]
            n=(len(ids)+9)//10
            chosen=sorted(issued,key=lambda v:(-float(v[m]),v["id"]))[:n]
            assert [int(x[m+"_rank"]) for x in chosen]==list(range(1,n+1))
            assert sum(x["id"] in worst for x in chosen)==int(r["hits"])
            assert sum(x["id"] not in known for x in chosen)==int(r["unknown"])
    y=col(allrows,"sgp4")
    z=col(allrows,"adaptive")
    intervals=load(folder/"intervals.csv")
    loss={}
    for m in ("constant","frozen","rolling","history","bstar","altitude"):
        x=col(allrows,("sgp4_" if m in ("constant","frozen","rolling") else "radius_")+m)
        loss[m]=np.mean(np.where(y>x,.9*(y-x),.1*(x-y)))
        stat,=[r for r in intervals if r["rule"]==m and r["method"]=="sgp4" and r["window"]=="pooled"]
        assert np.isclose(loss[m],float(stat["quantile_loss"])) and sum(y<=x)==int(stat["covered"])
    return dict(group=g,ids=receipt["ids"],pairs=len(y),missing=sum(int(r["missing"]) for r in coverage),
                abstentions=sum(int(r["abstained"]) for r in coverage),sgp4=np.median(y),adaptive=np.median(z),
                change_pct=100*(np.median(z)/np.median(y)-1),constant_loss=loss["constant"],frozen_loss=loss["frozen"],
                loss_change_pct=100*(loss["frozen"]/loss["constant"]-1),coverage=np.mean(y<=col(allrows,"sgp4_frozen")))


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["primary"],["reserved"]): raise ValueError("Specify phase")
    groups=PRIMARY if sys.argv[1]=="primary" else ["dmsp13"]
    rows=[check(g) for g in groups]
    dest=ROOT/(sys.argv[1]+".csv")
    save(dest,rows)
    seal(dest.with_suffix(".json"),dict(hash=digest(dest),code=digest(Path(__file__))))
    print(dest.read_text())
