"""Replay follow-up prioritization with forecast-time information only."""
import csv
from collections import defaultdict
from types import SimpleNamespace
from pathlib import Path
import joblib
import numpy as np
from sgp4.api import Satrec
from threadpoolctl import threadpool_limits
from research.rolling_sgp4 import (OUT,root,START,DAY,DAYS,CLEAN,inputs,stamp,read,load,
                                    save_csv,fingerprint,KEYS,FULL)
from research.phase_ml import matrix
from research.rolling_eval import threshold,col

DEST=OUT/"issuance-v2"
RULES=("frozen","history","low_altitude","abs_bstar")


def issue(tracks,day,weather,models):
    cutoff=START["cz6a"]+day*DAY
    rows=[]
    failed=[]
    for k,(times,sats) in sorted(tracks.items()):
        i=int(np.searchsorted(times,cutoff,side="right"))-1
        if i<2 or times[i]<cutoff-3*DAY or times[i-2]<times[i]-14*DAY:
            continue
        s=sats[i]
        target=SimpleNamespace(jdsatepoch=s.jdsatepoch+30,jdsatepochF=s.jdsatepochF)
        result=inputs(times[:i+1],sats[:i+1],i,target,weather)
        if result is None:
            failed.append(dict(day=day,id=k,origin=float(times[i])))
            continue
        _,feat=result
        rows.append(dict(day=day,id=k,origin=times[i],**feat))
    for arm,(model,fields,factor) in models.items():
        estimates=np.maximum(1.,np.expm1(model.predict(matrix(rows,fields))))*factor
        for r,v in zip(rows,estimates):
            r[arm]=v
    for r in rows:
        r["low_altitude"]=-r["altitude"]
        r["abs_bstar"]=abs(r["bstar"])
    for m in RULES:
        for rank,r in enumerate(sorted(rows,key=lambda r:-r[m]),1):
            r[m+"_rank"]=rank
    return rows,failed


def main():
    DEST.mkdir(exist_ok=True)
    src=root("cz6a")/"elements.csv"
    paths=[Path(__file__),Path("research/rolling_sgp4.py"),src,CLEAN/"weather.json",OUT/"scale.joblib",
           OUT/"audit/history_scale.joblib",OUT/"calibration.csv",OUT/"features.csv"]
    stamp(DEST/"inputs.json",dict(hash=fingerprint(paths)))
    weather=read(CLEAN/"weather.json")
    cal=load(OUT/"calibration.csv")
    features={(r["event"],r["id"],r["day"]):r for r in load(OUT/"features.csv") if r["split"]=="cal"}
    cf=[features[(r["event"],r["id"],r["day"])] for r in cal]
    models={}
    for arm,net,fields in (("frozen",joblib.load(OUT/"scale.joblib")["model"],KEYS),
                           ("history",joblib.load(OUT/"audit/history_scale.joblib"),FULL)):
        raw=np.maximum(1.,np.expm1(net.predict(matrix(cf,fields))))
        models[arm]=(net,fields,threshold(col(cal,"sgp4")/raw))
    tracks=defaultdict(lambda:([],[]))
    with src.open(newline="") as f:
        for r in csv.DictReader(f):
            times,sats=tracks[r["id"]]
            times.append(float(r["epoch"]))
            sats.append(Satrec.twoline2rv(r["one"],r["two"]))
    for k,(t,s) in list(tracks.items()):
        assert np.all(np.diff(t)>0)
        tracks[k]=(np.array(t),s)
    batches={}
    for day in DAYS:
        path=DEST/f"day-{day}.csv"
        if not path.exists():
            rows,failed=issue(tracks,day,weather,models)
            stamp(DEST/f"failed-{day}.json",failed)
            save_csv(path,rows)
        batches[day]=load(path)
    stamp(DEST/"issued.json",dict(hash=fingerprint([DEST/f"day-{d}.csv" for d in DAYS]),
                                  n=sum(map(len,batches.values()))))
    labels={(int(r["day"]),r["id"]):r for r in load(OUT/"predictions.csv")}
    assert set(labels)<={(d,r["id"]) for d,rows in batches.items() for r in rows}
    table=[]
    for d,rows in batches.items():
        n=int(np.ceil(.1*len(rows)))
        scored=[r for r in rows if (d,r["id"]) in labels]
        assert all(labels[d,r["id"]]["origin"]==r["origin"] for r in scored)
        worst=sorted(scored,key=lambda r:-float(labels[d,r["id"]]["sgp4"]))[:int(np.ceil(.1*len(scored)))]
        ids={r["id"] for r in worst}
        for m in RULES:
            chosen=[r for r in rows if int(r[m+"_rank"])<=n]
            assert len(chosen)==n
            known=[r for r in chosen if (d,r["id"]) in labels]
            table.append(dict(day=d,method=m,failed=len(read(DEST/f"failed-{d}.json")),issued=len(rows),matched=len(scored),slots=n,
                              unknown=n-len(known),large=len(ids),hits=sum(r["id"] in ids for r in known),
                              random_expected=n*len(ids)/len(rows)))
    for m in RULES:
        group=[r for r in table if r["method"]==m]
        table.append(dict(day="pooled",method=m,**{k:sum(r[k] for r in group) for k in group[0]
                                                 if k not in ("day","method")}))
    save_csv(DEST/"summary.csv",table)
    stamp(DEST/"complete.json",dict(hash=fingerprint([DEST/"issued.json",DEST/"summary.csv",OUT/"predictions.csv"])))


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
