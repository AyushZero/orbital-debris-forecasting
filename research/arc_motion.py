"""Independent gravitational reference plus orbit-averaged phase dynamics."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
import torch
from numba import njit
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
from astropy import units as u
from research.orbit_gravity import extended, propagate, state, R, MU
from research.free_orbit import ROOT, DAY, CLEAN, read, atomic, elements
from research.s07_orbit import phase

OUT = Path("results/arc-motion-v1")


@njit(cache=True)
def back(y,times,env,upper=2100000.):
    feat = np.zeros(4)
    out = np.empty((len(times),6))
    out[-1] = y
    t = times[-1]
    for i in range(len(times)-2,-1,-1):
        direction = 1. if times[i]>t else -1.
        while direction*(times[i]-t)>0:
            end = min(times[i],t+60.) if direction>0 else max(times[i],t-60.)
            dt = end-t
            a = extended(t,y,0.,env,feat)
            b = extended(t+dt/2,y+dt*a/2,0.,env,feat)
            c = extended(t+dt/2,y+dt*b/2,0.,env,feat)
            d = extended(end,y+dt*c,0.,env,feat)
            y = y+dt/6*(a+2*b+2*c+d)
            t = end
            if not R+120000<y[0]/(1+y[1]*np.cos(y[5])+y[2]*np.sin(y[5]))<=R+upper:
                raise ArithmeticError
        out[i] = y
    return out


@lru_cache(16)
def bodies(block):
    t = Time(block*64*DAY+np.arange(112*24+2)*3600.,format="unix")
    earth = get_body_barycentric("earth",t)
    return np.ascontiguousarray(np.hstack([(get_body_barycentric(b,t)-earth).xyz.to_value(u.m).T
                                        for b in ("sun","moon")]))


def env(start):
    block = int(start//(64*DAY))
    i = int(start//3600)-block*64*24
    a = start%3600/3600
    v = bodies(block)
    # Zero area reference. Drag and radiation pressure are absent here.
    return ((1-a)*v[i:i+1100]+a*v[i+1:i+1101],np.zeros((1,41)),np.zeros(1),np.zeros(2),0.)


def arc(x,days,wide=False):
    y = elements(torch.tensor(x[-1,1:7])).numpy()
    t = (x[:,0]-x[-1,0])/DAY
    code = "ok"
    try:
        states = back(y,x[:,0]-x[0,0],env(x[0,0]),4000000. if wide else 2100000.)
        pos = np.stack([state(z)[:3] for z in states])
        residual = -phase(pos,x,True)[0]/1000
    except ArithmeticError:
        residual = np.zeros(len(x))
        code = "domain"
    orbit = env(x[-1,0])
    rows = []
    for day in days:
        try:
            end = (back(y,np.array([day*DAY,0.]),orbit,4000000.)[0] if wide else
                   propagate(y,day*DAY,0.,orbit))
            z = state(end)/1000
            p = z[:3]
            axis = np.cross(p,z[3:])
            tangent = np.cross(axis/np.linalg.norm(axis),p)
            rows.append((p.tolist(),tangent.tolist()))
        except ArithmeticError:
            rows.append((None,None))
    return dict(t=t.tolist(),res=residual.tolist(),status=code,origin=float(x[-1,0]),y=y.tolist()),rows


def one(job):
    r,index = job
    path = OUT/"arcs"/(r["id"]+"-"+str(index)+".json")
    if path.exists():
        return read(path)
    x = np.load(CLEAN/(r["id"]+".npy"))[:,:7]
    assert x[r["n"]-1,0]==r["origin"]
    if index:
        i = np.searchsorted(x[:,0],r["origin"]+index*45*DAY)
        if i>=len(x) or x[i,0]>r["origin"]+(index*45+7)*DAY:
            return []
        j = np.searchsorted(x[:,0],x[i,0]-14*DAY)
        if i-j<2 or x[i,0]-x[j,0]<7*DAY:
            return []
    else:
        i,j = r["n"]-1,0
    targets = []
    for h,tol in [(7,.5),(30,1.)]:
        k = np.argmin(abs(x[:,0]-x[i,0]-h*DAY))
        d = (x[k,0]-x[i,0])/DAY
        if abs(d-h)<=tol:
            if not index:
                assert x[k,0]==r["epochs"][str(h)]
            targets.append((h,d,k))
    if not targets:
        return []
    hist,states = arc(x[j:i+1],[d for h,d,k in targets])
    result = [dict(**hist,id=r["id"],cloud=r["cloud"],split=r["split"],index=index,h=h,
               days=d,p=p,u=u,truth=(x[k,1:4]/1000).tolist())
               for (p,u),(h,d,k) in zip(states,targets)]
    atomic(path,result)
    return result


if __name__=="__main__":
    (OUT/"arcs").mkdir(parents=True,exist_ok=True)
    split = [r for r in read(ROOT/"split.json") if r["split"] in ("train","validation")]
    assert len(split)==len({r["id"] for r in split})==2418
    with ProcessPoolExecutor(5) as pool:
        for part,jobs in [("val",[(r,0) for r in split if r["split"]=="validation"]),
                          ("train",[(r,0) for r in split if r["split"]=="train"]),
                          ("extra",[(r,1) for r in split if r["split"]=="train"])]:
            rows = []
            for i,batch in enumerate(pool.map(one,jobs,chunksize=5),1):
                rows.extend(batch)
                if i%500==0:
                    print(part,i,len(rows),flush=True)
            atomic(OUT/(part+".json"),rows)
            print(part,len(rows),flush=True)
