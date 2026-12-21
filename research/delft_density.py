"""Predict next-day log-density change using only completed space-weather bins."""
import hashlib
from datetime import datetime, timezone
from functools import lru_cache
from zipfile import ZipFile
from collections import defaultdict
import numpy as np
from research.energy_prepare import gfz
from research.delft_inventory import ROOT, Path, lock, read

FILES={
    "tida-CHAMP.zip":"f4931f8ea203af0f2463a3d51932b02d",
    "tida-GRACE%20A-B.zip":"ba081b7a5ea1de9bb2bc96d4e14b9f5e",
    "tida-Swarm.zip":"dd9b54717746013a0df9bc7cb8a12cce",
    "delft-storm.zip":"7fc191137bdb9544a34e34276c10ceb8"}
weather=lru_cache(None)(gfz)


def features(b):
    w=weather()
    ap=np.log1p([w[j//8][1+j%8] for j in range(b-1,b-17,-1)])
    flux=w[b//8-1][0]/100
    return [1,flux,ap[0],ap[:3].mean(),ap[:8].mean(),ap[8:].mean(),ap[:8].max(),
            ap[0]-ap[1],flux*(ap[0]-ap[:8].mean())]


def measurements():
    seen=set()
    bins=defaultdict(list)
    for name,md5 in FILES.items():
        path=Path("data/raw")/name
        if hashlib.md5(path.read_bytes()).hexdigest()!=md5:
            raise ValueError(name)
        with ZipFile(path) as z:
            for p in z.namelist():
                if p.endswith("/pod_acc_effective.csv"):
                    sat=p.split("/")[-2].split("_")[0]
                elif "/density_" in p and p.endswith(".csv"):
                    sat=p.split("/")[-1][8:-4]
                else:
                    continue
                sat=sat.lower().replace("-","")
                with z.open(p) as f:
                    for line in f:
                        if line.startswith((b"#",b"time")) or not line.strip():
                            continue
                        stamp,value,*_=line.split(b",",2)
                        key=sat,stamp.strip()
                        if key in seen:
                            continue
                        try:
                            rho=float(value)
                        except ValueError:
                            continue
                        if np.isfinite(rho) and rho>0:
                            seen.add(key)
                            b=int(datetime.fromisoformat(key[1].decode()).replace(tzinfo=timezone.utc).timestamp()//10800)
                            bins[sat,b].append(np.log(rho))
    print("unique",len(seen),"bins",len(bins))
    return {k:np.median(v) for k,v in bins.items()}


def fit():
    bins=measurements()
    cut=int(datetime(2007,1,1,tzinfo=timezone.utc).timestamp()//10800)
    rows=[]
    for sat,b in sorted(bins):
        try:
            a=np.array([bins[sat,j] for j in range(b-8,b+8)])
        except KeyError:
            continue
        if b-8<cut<=b+7:
            continue
        rows.append([b<cut,a[8:].mean()-a[:8].mean(),*features(b)])
    data=np.array(rows)
    train=data[:,0]>0
    x,y=data[:,2:],data[:,1]
    X=x[train]
    beta=np.linalg.solve(X.T@X+10*np.eye(X.shape[1]),X.T@y[train])
    for mask in (train,~train):
        print(mask.sum(),"MAE persistence vs forecast",abs(y[mask]).mean(),abs(y[mask]-x[mask]@beta).mean())
    lock(ROOT/"density.json",beta.tolist())


@lru_cache(None)
def forecast(b):
    return float(np.clip(np.dot(features(b),read(ROOT/"density.json")),-.7,.7))


if __name__=="__main__":
    fit()
