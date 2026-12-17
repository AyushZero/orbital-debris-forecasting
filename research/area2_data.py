"""Prepare time-tagged prefix sets for the energy-anchored encoder."""
from collections import defaultdict,Counter
import csv
import hashlib
from pathlib import Path
import numpy as np
from sgp4.api import Satrec
from debris.run import prefix,fingerprint
from debris.report import read
from debris.prepare import atomic,RAW,CLEAN,DAY,utc
from research.energy_area import daily
from research.transfer_data import EVENTS,root
from research.catalogue_reference import OUT as REF,save_csv,label
from research.tle_pool import records

OUT=Path("results/area-v2")
EARLY=("fengyun","iridium","cosmos2251")
FACTORS=np.array([.25,.5,1.,2.,4.])


def track(cloud,key):
    return np.load((CLEAN if cloud in EARLY else root(cloud)/"tracks")/f"{key}.npy")


def selection():
    base=records(REF/"events-30d.csv")
    result=[]
    for cloud in EARLY:
        rows=[r for r in base if r["cloud"]==cloud and r["status"]=="ok"]
        rows.sort(key=lambda r:hashlib.sha256(r["id"].encode()).digest())
        assert len(rows)>=96
        for i,r in enumerate(rows[:96]):
            result.append(dict(cloud=cloud,id=r["id"],split="fit" if i<80 else "validation",
                               origin=float(r["origin"]),epoch=float(r["epoch"])))
    for event in EVENTS:
        for r in records(root(event)/"eligibility.csv"):
            if r["status"]=="eligible" and r["horizon"]=="30":
                result.append(dict(cloud=event,id=r["id"],split="evaluation",
                                  origin=float(r["origin"]),epoch=float(r["epoch"])))
    assert len({r["id"] for r in result})==len(result)==1094
    assert max(r["epoch"] for r in result if r["split"]!="evaluation")<min(
        r["origin"] for r in result if r["split"]=="evaluation")
    return result


def extract(rows,paths):
    wanted={}
    for r in rows:
        x=track(r["cloud"],r["id"])
        i=prefix(x)[0]
        assert x[i,0]==r["origin"] and x[label(x,i,30),0]==r["epoch"]
        wanted[r["id"]]=dict.fromkeys(x[:i+1,0])
    for path in paths:
        with path.open(encoding="utf-8-sig",newline="") as f:
            for r in csv.DictReader(f):
                k=r.get("id") or r.get("NORAD_CAT_ID")
                if k not in wanted:
                    continue
                t=float(r["epoch"]) if "epoch" in r else utc(r["EPOCH"])
                if t not in wanted[k] or wanted[k][t] is not None:
                    continue
                s=Satrec.twoline2rv(r.get("one") or r["TLE_LINE1"],r.get("two") or r["TLE_LINE2"])
                assert s.satnum==int(k)
                wanted[k][t]=s
    return wanted


def features(sats,weather):
    t=np.array(sorted(sats))
    assert all(sats.values())
    values=[sats[u] for u in t]
    a=np.array([s.a*s.radiusearthkm for s in values])
    b=np.array([s.bstar for s in values])
    dt=np.diff(t,prepend=t[0])/DAY
    freq=np.array([weather[int(u//DAY)-1][:2] for u in t])
    fit=daily(sats,weather)
    prior=fit["area"]
    sets=np.column_stack(((t-t[-1])/(14*DAY),np.log1p(dt),np.arcsinh((a-a[0])*10),
        np.arcsinh(b*1e4),np.arcsinh((b-np.median(b))*1e4),
        (freq[:,0]-120)/80,np.log1p(freq[:,1])))
    last=values[-1]
    global_x=np.array([(a[-1]-6978.)/400,last.ecco*20,np.cos(last.inclo),
        np.log(prior/.02),np.log1p(fit.get("prior_loss_m",0))/5,
        np.arcsinh(fit.get("observed_loss_m",0)/100)/4,
        np.log(fit.get("area30",prior)/fit.get("area300",prior)),
        np.log1p(len(t))/4,np.arcsinh(np.median(b)*1e4)])
    assert np.isfinite(sets).all() and np.isfinite(global_x).all()
    return dict(series=sets.tolist(),context=global_x.tolist(),prior=prior,estimate=fit["estimate"])


def main():
    OUT.mkdir(exist_ok=True)
    folder=OUT/"features"
    folder.mkdir(exist_ok=True)
    rows=selection()
    paths=sorted(RAW.glob("gp-annual-20[01]*.csv"))+[root(e)/"elements.csv" for e in EVENTS]
    cfg=dict(rows=rows,hash=fingerprint([Path(__file__),Path("research/energy_area.py"),
          *sorted(Path("debris").glob("*.py")),CLEAN/"weather.json",*paths,*[
          (CLEAN if r["cloud"] in EARLY else root(r["cloud"])/"tracks")/(r["id"]+".npy") for r in rows]]))
    manifest=OUT/"inputs.json"
    if manifest.exists() and read(manifest)!=cfg:
        raise ValueError("Changed selection, features or inputs")
    atomic(manifest,cfg)
    save_csv(OUT/"selection.csv",rows)
    weather={int(k):v for k,v in read(CLEAN/"weather.json").items()}
    pending=[r for r in rows if not (folder/(r["id"]+".json")).exists()]
    if pending:
        sats=extract(pending,paths)
        for i,r in enumerate(pending):
            k=r["id"]
            atomic(folder/f"{k}.json",features(sats[k],weather))
            if (i+1)%128==0:
                print(i+1,flush=True)
    early=Counter()
    for name in EVENTS:
        for row in records(root(name)/"frozen/scores.csv"):
            if row["days"]=="30":
                prior=read(folder/(row["id"]+".json"))["prior"]
                assert abs(prior-float(row["energy_area"]))<1e-12
    for r in rows:
        early[r["split"]]+=1
    atomic(OUT/"features-complete.json",early)
    print(early)


if __name__=="__main__":
    main()
