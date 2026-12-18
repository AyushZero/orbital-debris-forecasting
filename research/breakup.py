"""Practical controlled breakup reconstruction with optional outlier refinement."""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from research.release_solver import reconstruct
from research.reconstruct import predict


def refine(parent,track,fit):
    """Keep the common release time fixed. Return status even if no update is used."""
    if fit["failed"]:
        return dict(fit,refinement="failed_base")
    times = np.array(track["seconds"],float)
    obs = np.array(track["position_m"],float)
    delay = fit["delay"]
    def residual(x):
        return (predict(parent,delay,x[:3],.02*np.exp(x[3]),times)-obs).ravel()
    start = np.r_[fit["dv"],np.log(fit["area"]/.02)]
    r = residual(start)
    peak = float(np.max(np.abs(r)))
    out = dict(fit,peak_residual_m=peak,refinement="below_threshold")
    if peak<=50.:
        return out
    bounds = np.r_[[np.inf]*3,np.log(10.)]
    opt = least_squares(residual,np.clip(start,-bounds,bounds),jac="3-point",bounds=(-bounds,bounds),
                        x_scale="jac",loss="soft_l1",f_scale=10.,max_nfev=30)
    out["refine_nfev"] = opt.nfev
    if not opt.success:
        return dict(out,refinement="failed_kept_base")
    if opt.cost>=100*np.sum(np.hypot(1.,r/10)-1.):
        return dict(out,refinement="kept_base")
    area = float(.02*np.exp(opt.x[3]))
    end = predict(parent,delay,opt.x[:3],area,[86400.])[0]
    return dict(out,refinement="refined",area=area,dv=opt.x[:3].tolist(),
                rms=float(np.sqrt(np.mean(opt.fun**2))),
                area_bound=int(np.isclose(area,[.002,.2]).any()),position_24h_m=end.tolist())


def apply(data,result):
    if result["fallback"]:
        raise ValueError("Insufficient converged free-time fits for robust refinement")
    rows = []
    for track,fit in zip(data["tracks"],result["shared"],strict=True):
        if track["id"]!=fit["id"]:
            raise ValueError("Track and fit IDs differ")
        rows.append(refine(data["parent"],track,fit))
    return dict(result,shared=rows,refinement_enabled=True,
                failed_refinements=sum(r["refinement"]=="failed_kept_base" for r in rows))


def run(data,refine_outliers=False):
    result = reconstruct(data)
    return apply(data,result) if refine_outliers else dict(result,refinement_enabled=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations",type=Path)
    parser.add_argument("--refine-outliers",action="store_true")
    args = parser.parse_args()
    data = json.loads(args.observations.read_text(encoding="utf-8-sig"))
    print(json.dumps(run(data,args.refine_outliers),indent=2,allow_nan=False))


if __name__=="__main__":
    main()
