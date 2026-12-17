"""Timed SGP4 features. Same-epoch TEME positions are in kilometres."""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from sgp4.api import Satrec
from debris.prepare import DAY, CLEAN, utc, atomic
from debris.run import fingerprint
from research.catalogue_reference import save_csv
from research.sgp4_states import features, clone
from research.phase_ml import FULL, angle, rotate
from research.transfer_data import EVENTS, root

OUT=Path("results/adaptive-sgp4-v1")
START={k:v[2] for k,v in EVENTS.items()}
START["resurs-late"]=utc("2021-01-01")
DAYS=range(60,381,40)
EXTRA="consensus scatter smooth hindcast hind_error has_hind".split()
KEYS=FULL+EXTRA


def read(path):
    return json.loads(path.read_text())


def load(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def stamp(path,config):
    if path.exists():
        if read(path)!=config:
            raise ValueError(f"Changed inputs for {path}. Use a new tag.")
    else:
        atomic(path,config)


def predict(s,t):
    code,r,v=s.sgp4(t.jdsatepoch,t.jdsatepochF)
    x=np.array((*r,*v))
    return None if code or not np.isfinite(x).all() else x


def phase(x,y):
    return float(angle(x[None,:],y[None,:3])[0])


def nearest(times,target,tolerance):
    j=int(np.argmin(abs(times-target)))
    return j if abs(times[j]-target)<=tolerance else None


def inputs(times,sats,i,target,weather):
    # Target supplies only the forecast clock. No target elements enter features.
    s=sats[i]
    base=predict(s,target)
    if base is None:
        return None
    left=np.searchsorted(times,times[i]-14*DAY)
    prefix=sats[left:i+1]
    x=np.zeros((len(prefix),8))
    x[:,0]=times[left:i+1]
    x[:,7]=[p.bstar for p in prefix]
    result=features(x,s,weather)
    smooth=predict(clone(s,result["median_b"]),target)
    other=[predict(p,target) for p in prefix[-7:]]
    shifts=[phase(base,y) for y in other if y is not None]
    consensus=float(np.median(shifts))
    j=nearest(times[:i],times[i]-30*DAY,3*DAY)
    hind=predict(sats[j],s) if j is not None else None
    now=predict(s,s)
    if now is None:
        return None
    result.update(consensus=consensus,scatter=np.median(abs(np.array(shifts)-consensus)),
                  smooth=phase(base,smooth) if smooth is not None else 0.,
                  smooth_missing=int(smooth is None),consensus_missing=int(len(shifts)<2),
                  invalid_members=len(other)-len(shifts),has_hind=int(hind is not None),
                  hindcast=phase(hind,now) if hind is not None else 0.,
                  hind_error=np.linalg.norm(hind[:3]-now[:3]) if hind is not None else 0.)
    return base,result


def group(name,weather):
    tracks=defaultdict(list)
    with (root(name)/"elements.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            tracks[r["id"]].append((float(r["epoch"]),r["one"],r["two"]))
    rows=[]
    for k,track in tracks.items():
        times=np.array([r[0] for r in track])
        assert np.all(np.diff(times)>0)
        sats=[Satrec.twoline2rv(a,b) for _,a,b in track]
        assert all(s.satnum==int(k) for s in sats)
        for day in DAYS:
            cutoff=START[name]+day*DAY
            i=int(np.searchsorted(times,cutoff,side="right"))-1
            r=dict(event=name,id=k,day=day,cutoff=cutoff,status="no_recent",
                   split="test" if name=="cz6a" else ("fit" if day<=220 else "cal"))
            rows.append(r)
            if i<0 or times[i]<cutoff-3*DAY:
                continue
            r.update(origin=times[i],status="short")
            if i-np.searchsorted(times,times[i]-14*DAY)+1<3:
                continue
            r["status"]="missing_label"
            j=nearest(times,times[i]+30*DAY,DAY)
            if j is None:
                continue
            r.update(epoch=times[j],status="invalid")
            out=inputs(times[:i+1],sats[:i+1],i,sats[j],weather)
            truth=predict(sats[j],sats[j])
            if truth is None or out is None:
                continue
            base,feat=out
            r.update(status="ok",**feat,target=phase(base,truth))
            r.update({"base_"+a:y for a,y in zip("xyzuvw",base)})
            r.update({"truth_"+a:y for a,y in zip("xyz",truth)})
    return rows


def prepare():
    OUT.mkdir(exist_ok=True)
    paths=[Path(__file__),CLEAN/"weather.json",Path("ADAPTIVE_SGP4.md"),
           *[Path("research")/(p+".py") for p in ("phase_ml","sgp4_states","transfer_data")],
           *[root(g)/"elements.csv" for g in START]]
    stamp(OUT/"inputs.json",dict(hash=fingerprint(paths),starts=START))
    weather=read(CLEAN/"weather.json")
    rows=[]
    for name in START:
        path=OUT/(name+".csv")
        if not path.exists():
            save_csv(path,group(name,weather))
        rows.extend(load(path))
        print(name,len(rows),flush=True)
    counts=[]
    for g in START:
        for d in DAYS:
            sample=[r for r in rows if r["event"]==g and int(r["day"])==d]
            assert len({r["id"] for r in sample})==len(sample)>0
            counts.append(dict(event=g,day=d,total=len(sample),
                  **{k:sum(r["status"]==k for r in sample) for k in ("no_recent","short","missing_label","invalid","ok")}))
    save_csv(OUT/"coverage.csv",counts)
    valid=[r for r in rows if r["status"]=="ok"]
    assert all(float(r["origin"])<=float(r["cutoff"])<float(r["epoch"]) for r in valid)
    assert not {r["id"] for r in valid if r["split"]!="test"}&{r["id"] for r in valid if r["split"]=="test"}
    for g in START:
        sample=[r for r in valid if r["event"]==g]
        for d in DAYS:
            earlier=[float(r["epoch"]) for r in sample if int(r["day"])<d]
            later=[float(r["origin"]) for r in sample if int(r["day"])==d]
            if earlier and later:
                assert max(earlier)+5*DAY<=min(later)
    assert max(float(r["epoch"]) for r in valid if r["split"]!="test")+5*DAY<=min(
        float(r["origin"]) for r in valid if r["split"]=="test")
    save_csv(OUT/"features.csv",valid)
    cfg={s:dict(n=len([r for r in valid if r["split"]==s]),
                ids=len({r["id"] for r in valid if r["split"]==s})) for s in ("fit","cal","test")}
    cfg["hash"]=fingerprint([OUT/"features.csv",OUT/"coverage.csv"])
    stamp(OUT/"prepared.json",cfg)
    print(cfg)


if __name__=="__main__":
    assert sys.argv[1:]==["prepare"]
    prepare()
