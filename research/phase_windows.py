"""Origin-causal phase features and disjoint-object rolling examples in TEME, km."""
import csv
import json
from pathlib import Path
from collections import Counter
import numpy as np
from sgp4.api import Satrec
from debris.prepare import CLEAN, RAW, DAY, utc, atomic
from research.sgp4_states import clone

ROOT = Path("results/full-train-v1")
OUT = Path("results/phase-study-v1")


def propagate(s,days):
    code,x,v = s.sgp4_tsince(float(days)*1440.)
    if code:
        return None
    return np.array(x),np.array(v)


def tangent(p,v):
    axis = np.cross(p,v)
    return np.cross(axis/np.linalg.norm(axis),p)


def angle(p,t,q):
    return np.arctan2(q@t,q@p)


def features(sats,t):
    # Backtest each old TLE at the last observed epoch. No future weather.
    s = sats[-1]
    p,v = propagate(s,0.)
    u = tangent(p,v)
    age = (t[-1]-t)/DAY
    b = np.array([a.bstar for a in sats])
    a = np.array([a.a*a.radiusearthkm for a in sats])
    peri = a[-1]*(1-s.ecco)-s.radiusearthkm
    mad = np.median(abs(b-np.median(b)))+1e-6
    z = clone(s,0.)
    smooth = clone(s,np.median(b))
    def phase_diff(days,ref):
        y,w = propagate(s,days) or (None,None)
        other = propagate(ref,days)
        if y is None or other is None:
            return 0.
        return angle(y,tangent(y,w),other[0])*np.linalg.norm(y)
    # Physical scales in km per day and km per day squared.
    zero = phase_diff(1,z)
    med = phase_diff(1,smooth)
    slope,intercept = np.polyfit(-age,a-a[-1],1)
    history = []
    for old,dt in zip(sats[:-1],age[:-1]):
        if dt<.5:
            continue
        pred = propagate(old,dt)
        if pred is not None:
            history.append((dt,angle(p,u,pred[0])*np.linalg.norm(p)/dt))
    def hist(limit):
        q = [v for d,v in history if d<=limit]
        return float(np.median(q)) if q else 0.
    fields = [(peri-600)/250,s.ecco*15,np.cos(s.inclo),age[0]/14,len(t)/25,
              *np.arcsinh([b[-1]*1e4,np.median(b)*1e4,mad*1e4,(b[-1]-np.median(b))/mad,
                           zero,med,slope*100,intercept*100,hist(3),hist(14)])]
    return np.clip(fields,-6,6).tolist(),float(peri),float(zero),float(med)


def examples(r,records):
    x = np.load(CLEAN/(r["id"]+".npy"))
    times = x[:,0]
    origins = [r["n"]-1]
    if r["split"]=="train":
        for j in range(1,7):
            i = int(np.searchsorted(times,r["origin"]+j*45*DAY))
            if i<len(times) and i>origins[-1]:
                origins.append(i)
    for i in origins:
        lo = int(np.searchsorted(times,times[i]-14*DAY)) if i!=origins[0] else 0
        if i-lo<2 or times[i]-times[lo]<7*DAY:
            continue
        hist = times[lo:i+1]
        sats = [Satrec.twoline2rv(*records[t]) for t in hist]
        assert all(s.satnum==int(r["id"]) for s in sats)
        f,peri,zero,med = features(sats,hist)
        for h,tol in ((7,.5),(30,1.)):
            j = int(np.argmin(abs(times-times[i]-h*DAY)))
            days = (times[j]-times[i])/DAY
            if abs(days-h)>tol:
                continue
            if i==origins[0]:
                assert times[j]==r["epochs"][str(h)]
            ref = Satrec.twoline2rv(*records[times[j]])
            q,_ = propagate(ref,0.)
            base = propagate(sats[-1],days)
            p,u = (None,None) if base is None else (base[0].tolist(),tangent(*base).tolist())
            yield dict(id=r["id"],cloud=r["cloud"],split=r["split"],first=i==origins[0],
                       origin=float(times[i]),epoch=float(times[j]),days=days,h=h,features=f,
                       peri=peri,zero=zero,med=med,p=p,u=u,truth=q.tolist())


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    rows = [r for r in json.loads((ROOT/"split.json").read_text()) if r["split"] in ("train","validation")]
    assert len(rows)==len({r["id"] for r in rows})==2418
    wanted = {r["id"]:{} for r in rows}
    for year in (2007,2008,2009,2010):
        with (RAW/f"gp-annual-{year}.csv").open(encoding="utf-8-sig",newline="") as stream:
            for a in csv.DictReader(stream):
                k = a["NORAD_CAT_ID"]
                if k in wanted:
                    wanted[k].setdefault(utc(a["EPOCH"]),(a["TLE_LINE1"],a["TLE_LINE2"]))
    data = []
    for i,r in enumerate(rows):
        data.extend(examples(r,wanted.pop(r["id"])))
        if i%500==0:
            print(i,len(data),flush=True)
    print(Counter((a["split"],a["first"],a["h"],a["peri"]<445,a["p"] is None) for a in data))
    atomic(OUT/"windows.json",data)


if __name__=="__main__":
    main()
