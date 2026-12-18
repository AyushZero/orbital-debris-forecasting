"""Reconstruct a shared synthetic breakup epoch with a linear impulse initializer."""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from research.reconstruct import validate, consensus, predict


def impulse_start(residual,x0):
    # Three one-sided columns at fixed area and epoch. Four extra propagations.
    base = residual(x0)
    eps = 1e-3
    A = np.column_stack([(residual(x0+d)-base)/eps for d in np.eye(len(x0))[:3]*eps])
    start = x0.copy()
    start[:3] = np.linalg.lstsq(A,-base,rcond=None)[0]
    return start


def estimate(parent,window,track,fixed=None,robust=False):
    lo,hi = window
    free = fixed is None
    if not free and not lo<=fixed<=hi:
        raise ValueError("Fixed release outside bracket")
    lower = np.r_[[-np.inf]*3,-np.log(10.),lo][:4+free]
    upper = np.r_[[np.inf]*3,np.log(10.),hi][:4+free]
    times = np.asarray(track["seconds"],float)
    obs = np.asarray(track["position_m"],float)

    def params(x):
        return float(x[4] if free else fixed),x[:3],float(.02*np.exp(x[3]))

    def residual(x):
        return (predict(parent,*params(x),times)-obs).ravel()

    steps = np.diag(([1e-5]*4+[.01])[:len(lower)])
    def jac(x):
        out = []
        for d in steps:
            a,b = np.maximum(lower,x-d),np.minimum(upper,x+d)
            out.append((residual(b)-residual(a))/np.sum(b-a))
        return np.stack(out,axis=1)

    x0 = np.r_[np.zeros(4),(lo+hi)/2][:len(lower)]
    start = impulse_start(residual,x0)
    opt = least_squares(residual,start,jac=jac,bounds=(lower,upper),x_scale="jac",
                        max_nfev=60,loss="soft_l1" if robust else "linear",f_scale=10.)
    delay,dv,area = params(opt.x)
    return dict(id=track["id"],delay=delay,dv=dv.tolist(),area=area,
                failed=int(not opt.success),nfev=opt.nfev,njev=opt.njev,
                passes=4+opt.nfev+2*len(start)*opt.njev,
                rms=float(np.sqrt(np.mean(opt.fun**2))),
                time_bound=int(min(delay-lo,hi-delay)<1e-4),
                area_bound=int(np.isclose(area,[.002,.2]).any()))


def reconstruct(data,robust=False):
    validate(data)
    p,w,tracks = (data[k] for k in ("parent","window","tracks"))
    free = [estimate(p,w,t,robust=robust) for t in tracks]
    delay,fallback = consensus(free,w)
    shared = [estimate(p,w,t,delay,robust) for t in tracks]
    for r in shared:
        r["position_24h_m"] = predict(p,delay,r["dv"],r["area"],[86400.])[0].tolist()
    return dict(release_seconds=delay,fallback=fallback,robust=robust,
                failed_fits=sum(r["failed"] for r in free+shared),independent=free,shared=shared)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations",type=Path)
    parser.add_argument("--robust",action="store_true",help="Apply soft-L1 loss at 10 m per coordinate")
    args = parser.parse_args()
    data = json.loads(args.observations.read_text(encoding="utf-8-sig"))
    result = reconstruct(data,args.robust)
    print(json.dumps(result,indent=2,allow_nan=False))


if __name__=="__main__":
    main()
