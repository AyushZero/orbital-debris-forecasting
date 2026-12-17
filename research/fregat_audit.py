"""Descriptive Fregat support audit. No fitting, selection or adaptive changes."""
from collections import defaultdict
from types import SimpleNamespace
from pathlib import Path
import numpy as np
from sgp4.api import Satrec
from research.calendar_data import OUT,DAY,load,read,save,digest,seal,predict
from research.confirm_eval import OLD,ROOT,col

DEST=OUT/"fregat-audit"


def older():
    folder=ROOT/"fregat"
    tracks=defaultdict(dict)
    for r in load(folder/"elements.csv"):
        tracks[r["id"]][float(r["epoch"])]=r
    missing=set()
    for path in (folder/"evaluation").glob("*/abstained.json"):
        missing.update((str(r["day"]),r["id"]) for r in read(path))
    rows=[]
    for r in load(folder/"timing.csv"):
        if r["status"] not in ("matched","missing"): continue
        k,t=r["id"],float(r["origin"])
        x=tracks[k][t]
        s=Satrec.twoline2rv(x["one"],x["two"])
        epochs=sorted(u for u in tracks[k] if t-14*DAY<=u<=t)
        rows.append(dict(id=k,day=r["day"],status="ok" if r["status"]=="matched" else "missing",
                         origin=t,ecc=s.ecco,perigee=(s.a*(1-s.ecco)-1)*s.radiusearthkm,
                         max_gap=max(np.diff(epochs))/DAY,abstained=int((r["day"],k) in missing)))
    return rows,load(folder/"evaluation/predictions.csv")


def recent(year):
    folder=OUT/str(year)
    rows=[r for r in load(folder/"fregat.csv") if r["status"] in ("ok","invalid","missing")]
    needed={(r["id"],float(r["origin"])):r for r in rows}
    by_id={r["id"] for r in rows}
    from sgp4.conveniences import sat_epoch_datetime
    with (folder/"pairs.txt").open() as f:
        for a in f:
            b=next(f)
            k=a[2:7]
            if k not in by_id: continue
            s=Satrec.twoline2rv(a,b)
            key=k,sat_epoch_datetime(s).timestamp()
            if key not in needed: continue
            r=needed.pop(key)
            assert abs(float(r["ecc"])-s.ecco)<1e-9
            target=SimpleNamespace(jdsatepoch=s.jdsatepoch+30,jdsatepochF=s.jdsatepochF)
            r["abstained"]=int(predict(s,target) is None)
    assert not needed
    return rows,load(folder/"fregat/predictions.csv")


def main():
    DEST.mkdir(exist_ok=True)
    features=load(OLD/"features.csv")
    cal_ids={(r["event"],r["day"],r["id"]) for r in load(OLD/"calibration.csv")}
    cal=[r for r in features if (r["event"],r["day"],r["id"]) in cal_ids]
    train=[r for r in features if r["split"]=="fit"]
    assert len(cal)==592 and len(train)==739
    support={}
    for key,group in (("fit",train),("cal",cal)):
        e=col(group,"ecc")
        h=col(group,"altitude")
        p=(h+6378.135)*(1-e)-6378.135
        support[key]=dict(n=len(group),max_ecc=max(e),min_perigee=min(p),max_perigee=max(p))
    seal(DEST/"support.json",support)
    diagnostics=[]
    strata=[]
    for tag,f in (("H07",older),("2024",lambda:recent(2024)),("2025",lambda:recent(2025))):
        rows,pred=f()
        lut={(r["day"],r["id"]):r for r in pred}
        for r in rows:
            if r["status"]=="ok":
                ref=lut[r["day"],r["id"]]
                assert float(ref["origin"])==float(r["origin"])
                r.update(error=float(ref["sgp4"]),radius=float(ref["sgp4_frozen"]))
        valid=[r for r in rows if r["status"]=="ok"]
        assert len(valid)==len(pred)
        e=col(valid,"ecc")
        p=col(valid,"perigee")
        diagnostics.append(dict(period=tag,eligible=len(rows),matched=len(valid),missing=sum(r["status"]=="missing" for r in rows),
             invalid=sum(r["status"]=="invalid" for r in rows),invalid_exact=sum(r["abstained"] for r in rows),
             median_ecc=np.median(e),median_perigee=np.median(p),median_max_gap=np.median(col(valid,"max_gap")),
             above_fit=int(sum(e>support["fit"]["max_ecc"])),above_cal=int(sum(e>support["cal"]["max_ecc"])),
             below_cal_perigee=int(sum(p<support["cal"]["min_perigee"]))))
        for name,mask in (("all",lambda r:True),("gap_le_3",lambda r:float(r["max_gap"])<=3),
            ("gap_gt_3",lambda r:float(r["max_gap"])>3),("perigee_lt_450",lambda r:float(r["perigee"])<450),
            ("perigee_ge_450",lambda r:float(r["perigee"])>=450)):
            sub=[r for r in rows if mask(r)]
            scored=[r for r in sub if r["status"]=="ok"]
            if not scored: continue
            y,x=col(scored,"error"),col(scored,"radius")
            strata.append(dict(period=tag,stratum=name,eligible=len(sub),n=len(y),coverage=np.mean(y<=x),
                       median_error=np.median(y),median_radius=np.median(x),unmatched=len(sub)-len(y)))
    save(DEST/"diagnostics.csv",diagnostics)
    save(DEST/"strata.csv",strata)
    seal(DEST/"complete.json",{k:digest(DEST/k) for k in ("support.json","diagnostics.csv","strata.csv")})


if __name__=="__main__":
    main()
