"""Estimate regularized effective A/m from prefix mean semimajor-axis decay."""
import csv
from pathlib import Path
import numpy as np
import pymsis
import torch
from sgp4.api import Satrec
from debris.model import MU,R,Hybrid
from debris.environment import drivers
from debris.run import prefix,fingerprint
from debris.prepare import RAW,CLEAN,DAY,atomic,utc
from debris.report import read
from research.extension import score
from research.area_extension import FOLDS
from research.catalogue_reference import save_csv

OUT=Path("results/energy-area")
PRIOR=.02


def ridge(exposure,a,sigma):
    # Fit a = intercept - (area / PRIOR) * expected_loss_at_prior.
    x=exposure-np.mean(exposure)
    y=a-np.mean(a)
    ratio=(sigma**2-x@y)/(sigma**2+x@x)
    return float(np.clip(PRIOR*ratio,.002,.2))


def daily(sats,weather):
    t=np.array(sorted(sats))
    assert all(sats.values())
    a=np.array([sats[u].a*sats[u].radiusearthkm*1000 for u in t])
    days=np.arange(int(t[0]//DAY),int(t[-1]//DAY)+1)
    inputs=np.array([drivers(weather,d*DAY,d*DAY,"persistence") for d in days])
    i=np.searchsorted(t,days*DAY,side="right")-1
    i=i.clip(min=0)
    e=np.array([sats[t[j]].ecco for j in i])[:,None]
    inc=np.array([sats[t[j]].inclo for j in i])[:,None]
    arg=np.array([sats[t[j]].argpo for j in i])[:,None]
    axis=a[i,None]
    E=2*np.pi*(np.arange(32)+.5)/32
    weight=1-e*np.cos(E)
    r=axis*weight
    h=(r-R)/1000
    if h.min()<120 or h.max()>2100:
        return dict(estimate="domain",area=PRIOR)
    f=np.arctan2(np.sqrt(1-e*e)*np.sin(E),np.cos(E)-e)
    lat=np.arcsin(np.sin(inc)*np.sin(f+arg))
    # Four local times at each quadrature point, with previous completed weather.
    u,v,w=np.indices((len(days),32,4)).reshape(3,-1)
    dates=days[u].astype("datetime64[D]").astype("datetime64[s]")
    rho=pymsis.calculate(dates,90.*w,np.degrees(lat[u,v]),h[u,v],f107s=inputs[u,0],
                f107as=inputs[u,1],aps=np.repeat(inputs[u,2:3],7,axis=1),version=2.)[:,0]
    rho=rho.astype(float).reshape(len(days),32,4).mean(axis=2)
    speed2=MU*(2/r-1/axis)
    omega=7.292115e-5
    dot=omega*np.sqrt(MU*axis*(1-e*e))*np.cos(inc)
    rel=np.sqrt(speed2-2*dot+(omega*r*np.cos(lat))**2)
    rate=2.2*PRIOR*axis**2/MU*rho*rel*(speed2-dot)
    loss=(rate*weight).mean(axis=1)
    assert np.isfinite(loss).all() and np.all(loss>0)
    exposure=np.clip(t[:,None]-days*DAY,0,DAY)@loss
    exposure-=exposure[0]
    area=ridge(exposure,a,100.)
    return dict(estimate="ok",area=area,bound=area in (.002,.2),prefix_records=len(t),
        area30=ridge(exposure,a,30.),area300=ridge(exposure,a,300.),
        prior_loss_m=float(exposure[-1]),observed_loss_m=float(a[0]-a[-1]))


@torch.no_grad()
def main():
    OUT.mkdir(exist_ok=True)
    base=Path("results/extension")
    groups={f:read(base/f/"n64/manifest.json")["ids"] for f in FOLDS}
    ids=sum(groups.values(),[])
    weather={int(k):v for k,v in read(CLEAN/"weather.json").items()}
    paths=sorted(RAW.glob("gp-annual-*.csv"))
    stamp=OUT/"manifest.json"
    cfg=dict(groups=groups,hash=fingerprint([Path(__file__),Path("research/extension.py"),
             *sorted(Path("debris").glob("*.py")),CLEAN/"weather.json",*paths,*[CLEAN/f"{k}.npy" for k in ids]]))
    if stamp.exists() and read(stamp)!=cfg:
        raise ValueError("Changed inputs")
    atomic(stamp,cfg)
    tracks={k:np.load(CLEAN/f"{k}.npy") for k in ids}
    needed={}
    for key,x in tracks.items():
        info=prefix(x)
        if info is not None and not (OUT/f"{key}.json").exists():
            needed[key]=dict.fromkeys(x[:info[0]+1,0])
    if needed:
        for path in paths:
            with path.open(encoding="utf-8-sig",newline="") as file:
                for r in csv.DictReader(file):
                    k=r["NORAD_CAT_ID"]
                    if k in needed:
                        t=utc(r["EPOCH"])
                        if t in needed[k] and needed[k][t] is None:
                            s=Satrec.twoline2rv(r["TLE_LINE1"],r["TLE_LINE2"])
                            assert s.satnum==int(k)
                            needed[k][t]=s
    rows=[]
    for fold,keys in groups.items():
        for k in keys:
            dest=OUT/f"{k}.json"
            if not dest.exists():
                row=dict(id=k,fold=fold,status="short_prefix")
                if k in needed:
                    row.update(daily(needed[k],weather))
                    model=Hybrid("fixed",reference=row["area"])
                    row.update(score(tracks[k],weather,{"energy":model}))
                atomic(dest,row)
            rows.append(read(dest))
        save_csv(OUT/"scores.csv",rows)
        print(fold,len(rows),flush=True)
    atomic(OUT/"complete.json",dict(count=len(rows)))


if __name__=="__main__":
    main()
