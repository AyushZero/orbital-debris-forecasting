"""Common-epoch breakup reconstruction in the controlled S05 force model."""
import argparse
from functools import lru_cache
import json
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
import torch

from research.simulator import Hybrid, atmosphere, propagate


@lru_cache(None)
def physics():
    return Hybrid("fixed",forces={"j2","drag"}),atmosphere(1.)


def validate(data):
    parent = np.asarray(data["parent"],float)
    lo,hi = data["window"]
    if parent.shape!=(6,) or not np.isfinite(parent).all() or not 0<=lo<hi<86400:
        raise ValueError("Expected a finite parent state and a release window within the first day")
    tracks = data["tracks"]
    if len(tracks)<3 or len({r["id"] for r in tracks})!=len(tracks):
        raise ValueError("Need at least three distinct fragments")
    for r in tracks:
        t,x = np.asarray(r["seconds"],float),np.asarray(r["position_m"],float)
        if (t.ndim!=1 or len(t)<3 or x.shape!=(len(t),3) or not np.isfinite(x).all()
                or not np.isfinite(t).all() or t[0]<=hi or t[-1]>=86400 or not np.all(np.diff(t)>0)):
            raise ValueError("Supply at least three ordered finite positions after the bracket and before 24 h")


def predict(parent,delay,dv,area,times,step=60.):
    net,env = physics()
    state = torch.tensor(parent,dtype=torch.double)
    if delay:
        state = next(propagate(net,state,env,.02,[delay],step))
    state[3:] += torch.as_tensor(dv,dtype=torch.double)
    return np.stack([v[:3].numpy() for v in propagate(net,state,env,area,times,step,start=delay)])


def fit(parent,window,track,fixed=None,robust=False):
    lo,hi = window
    free = fixed is None
    x0 = np.zeros(4+int(free))
    lower = [-np.inf]*3+[-np.log(10.)]
    upper = [np.inf]*3+[np.log(10.)]
    if free:
        lower.append(lo)
        upper.append(hi)
        x0[-1] = (lo+hi)/2
    elif not lo<=fixed<=hi:
        raise ValueError("Fixed release outside bracket")
    obs = np.asarray(track["position_m"])
    times = np.asarray(track["seconds"],float)

    def unpack(x):
        return (float(x[4]) if free else float(fixed),x[:3],.02*np.exp(x[3]))

    def residual(x):
        return (predict(parent,*unpack(x),times)-obs).ravel()

    def jac(x):
        cols = []
        for d in np.diag(([1e-5]*4+[.01])[:len(x)]):
            a,b = np.maximum(lower,x-d),np.minimum(upper,x+d)
            cols.append((residual(b)-residual(a))/np.sum(b-a))
        return np.stack(cols,axis=1)

    result = least_squares(residual,x0,jac=jac,bounds=(lower,upper),x_scale="jac",
                           max_nfev=60,loss="soft_l1" if robust else "linear",f_scale=10.)
    delay,dv,area = unpack(result.x)
    return dict(id=track["id"],delay=delay,dv=dv.tolist(),area=area,
                failed=int(not result.success),nfev=result.nfev,
                rms=float(np.sqrt(np.mean(result.fun**2))),
                time_bound=int(min(delay-lo,hi-delay)<1e-4),
                area_bound=int(np.isclose(area,[.002,.2]).any()))


def consensus(estimates,window):
    good = [r["delay"] for r in estimates if not r["failed"]]
    return (float(np.median(good)),False) if len(good)>=3 else (sum(window)/2,True)


def reconstruct(data,robust=False):
    validate(data)
    p,w,tracks = (data[k] for k in ("parent","window","tracks"))
    free = [fit(p,w,t,robust=robust) for t in tracks]
    delay,fallback = consensus(free,w)
    shared = [fit(p,w,t,delay,robust) for t in tracks]
    for r in shared:
        r["position_24h_m"] = predict(p,delay,r["dv"],r["area"],[86400.])[0].tolist()
    return dict(release_seconds=delay,fallback=fallback,robust=robust,independent=free,shared=shared)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations",type=Path)
    parser.add_argument("--robust",action="store_true")
    args = parser.parse_args()
    data = json.loads(args.observations.read_text(encoding="utf-8-sig"))
    print(json.dumps(reconstruct(data,args.robust),indent=2,allow_nan=False))


if __name__=="__main__":
    main()
