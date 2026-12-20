"""Frozen transfer experiment and independent GCRS prediction."""
import json
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from sgp4.api import Satrec
from sgp4.conveniences import sat_epoch_datetime
from debris.prepare import transform
from research.free_orbit import predict, OUT, DAY, read
from research.full_train import base, o, fit, historical, digest, lock, FAIL
from research.tail_fit import infer, load_models
from research.phase_windows import features, tangent
from research.accuracy_compare import reference

SOURCE = OUT/"2006-026-v2.json"
RUN = OUT/"transfer"


@lru_cache(None)
def ensemble(arm):
    return load_models(read(OUT/"fits"/(arm+".json")))


def corrected(arm,f,d,p,u,z=0.,m=0.):
    if p is None:
        return None
    row = dict(features=f,days=d,p=list(p),u=list(u),zero=z,med=m)
    return infer(ensemble(arm),arm,[row])[0].tolist()


def independent(x,days):
    """Sorted GCRS [unix second, metres xyz, m/s xyz], returns positions in km."""
    x = np.asarray(x,dtype=float)
    if (x.ndim!=2 or len(x)<3 or x.shape[1]<7 or not np.isfinite(x).all()
            or np.any(np.diff(x[:,0])<=0) or not 7<=np.ptp(x[:,0])/DAY<=14
            or not days or not all(0<d<=31 for d in days) or days!=sorted(set(days))):
        raise ValueError("Expected 7-14 days of observations and increasing horizons up to 31 days")
    net,weather = base.setup()
    status,_,area,b = fit(x,x[:,0]-x[0,0],o.inputs(net,historical(x,weather)))
    env = o.inputs(net,o.context(weather,x[-1],31*DAY,"persistence"))[0]
    f,_,states = predict(x,[float(b[0]),float(b[1]),float(area)],status,env,days)
    return [dict(coupled=p,own=corrected("own",f,d,p,u),status=status)
            for d,(p,u) in zip(days,states)]


def observed(s):
    code,p,v = s.sgp4(s.jdsatepoch,s.jdsatepochF)
    if code:
        raise ValueError((s.satnum,code))
    return (sat_epoch_datetime(s).timestamp(),*p,*v,0.)


def one(r):
    path = RUN/(r["id"]+".json")
    if path.exists():
        return read(path)
    sats = [Satrec.twoline2rv(*pair) for pair in r["tle"]]
    x = transform([observed(s) for s in sats])
    assert x[-1,0]==r["origin"]
    hs = sorted(r["epochs"],key=int)
    days = [(r["epochs"][h]-r["origin"])/DAY for h in hs]
    rows = independent(x,days)
    f,_,z,m = features(sats,x[:,0])
    for h,d,row in zip(hs,days,rows):
        t = r["epochs"][h]
        y,code = reference(sats[-1],t)
        p,u = (None,None) if code else (y[:3].tolist(),tangent(y[:3],y[3:]).tolist())
        row.update(id=r["id"],cloud=r["group"],h=int(h),epoch=t,sgp4=p,
                   hybrid=corrected("hybrid",f,d,p,u,z,m))
    lock(path,rows)
    return rows


if __name__=="__main__":
    RUN.mkdir(exist_ok=True)
    files = [SOURCE,OUT/"coverage-v2.json",OUT/"fits"/"complete.json",
             *[OUT/"fits"/(k+".json") for k in ("own","hybrid")],
             *[Path("research")/(k+".py") for k in ("orbit_transfer","free_orbit","tail_fit","phase_windows")]]
    lock(RUN/"freeze.json",dict(inputs={str(p):digest(p) for p in files},primary=30,fail=FAIL))
    rows = []
    with ProcessPoolExecutor(5) as pool:
        for i,part in enumerate(pool.map(one,[r for r in read(SOURCE) if r["epochs"]]),1):
            rows.extend(part)
            if i%50==0:
                print(i,flush=True)
    assert len(rows)==617
    lock(RUN/"predictions.json",rows)
    print(len(rows))
