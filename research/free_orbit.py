"""Numerical path from historical Cartesian observations. No forward SGP4 or B-star."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from debris.prepare import DAY, atomic, CLEAN
from debris.model import elements, MU, R
from research.s19_replay import drift
from research.force_probe import ROOT
from research.s07_orbit import read

OUT = Path("results/orbit-study-v1")


def history_features(x,base,status):
    r,v = x[:,1:4],x[:,4:7]
    y = elements(torch.tensor(x[-1,1:7])).numpy()
    ecc = np.hypot(y[1],y[2])
    peri = (y[0]/(1+ecc)-R)/1000
    h = np.cross(r,v)
    cosi = h[-1,2]/np.linalg.norm(h[-1])
    t = (x[:,0]-x[-1,0])/DAY
    radius = np.linalg.norm(r,axis=1)
    # Specific energy in the static J2 potential suppresses short-period oscillations.
    energy = .5*(v*v).sum(1)-MU/radius*(1-.5*1.08262668e-3*(R/radius)**2*
                                       (3*(r[:,2]/radius)**2-1))
    axis = -MU/(2*energy)
    slope,offset = np.polyfit(t,axis-axis[-1],1)
    delta = axis-axis[-1]-slope*t-offset
    shift,dp,area = base
    features = [(peri-600)/250,ecc*15,cosi,-t[0]/14,len(x)/25,
                shift/3000,dp/60,np.log(area/.08),float(status=="ok"),
                np.arcsinh(slope/10),np.arcsinh(offset/10),np.arcsinh(np.median(abs(delta))/10),
                np.arcsinh(delta[-2]/10),np.arcsinh(t[-2]),np.arcsinh(np.ptp(delta)/100)]
    return np.clip(features,-6,6).tolist(),float(peri)


def predict(x,base,status,env,days):
    feats,peri = history_features(x,base,status)
    y = elements(torch.tensor(x[-1,1:7])).numpy()
    y[0] += base[1]
    y[5] += base[0]/np.linalg.norm(x[-1,1:4])
    stream = drift(y,base[2],env,60.,np.array(days)*DAY)
    states = []
    for d in days:
        z,_ = next(stream,(None,None))
        if z is None:
            states.append((None,None))
            continue
        p = z[:3]/1000
        axis = np.cross(p,z[3:])
        states.append((p.tolist(),np.cross(axis/np.linalg.norm(axis),p).tolist()))
    return feats,peri,states


def one(r):
    path = OUT/"numerical"/(r["id"]+".json")
    if path.exists():
        return read(path)
    rec = read(ROOT/"prepared"/path.name)
    assert rec["split"]==r["split"] and rec["origin"]==r["origin"]
    x = np.load(CLEAN/(r["id"]+".npy"))
    hist = x[:r["n"]]
    hs = [h for h in ("7","30") if h in r["epochs"]]
    days = [(r["epochs"][h]-r["origin"])/DAY for h in hs]
    with np.load(ROOT/"prepared"/path.with_suffix(".npz").name) as a:
        env = (*[a[f"arr_{j}"] for j in range(4)],a["arr_4"].item())
    f,peri,states = predict(hist,rec["base"],rec["status"],env,days)
    rows = []
    for h,d,(p,u) in zip(hs,days,states):
        target = x[np.searchsorted(x[:,0],r["epochs"][h])]
        assert target[0]==r["epochs"][h]
        rows.append(dict(id=r["id"],cloud=r["cloud"],split=r["split"],h=int(h),days=d,
                         peri=peri,features=f,p=p,u=u,truth=(target[1:4]/1000).tolist(),
                         status=rec["status"],zero=0.,med=0.))
    atomic(path,rows)
    return rows


if __name__=="__main__":
    (OUT/"numerical").mkdir(parents=True,exist_ok=True)
    rows = [r for r in read(ROOT/"split.json") if r["split"] in ("train","validation")]
    assert len(rows)==2418
    data = []
    with ProcessPoolExecutor(5) as pool:
        for i,part in enumerate(pool.map(one,rows),1):
            data.extend(part)
            if i%250==0:
                print(i,flush=True)
    atomic(OUT/"numerical.json",data)
    print(len(data))
