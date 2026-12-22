"""Orbit averaged MSIS 2.0 profiles. Separate retrospective weather diagnostic."""
import json
import numpy as np
import pymsis
from research.cloud_memory_train import BASE
from research.unified_env import weather

OUT = BASE.parent/"cloud-density-v1"
HEIGHTS = np.arange(100.,1101.,25.)


def drivers(days,data):
    # Only prior complete UTC days and a trailing mean, no centered averages.
    return np.array([[data[k-1][0],np.mean([data[j][0] for j in range(k-81,k)]),
                      np.mean(data[k-1][1:])] for k in days])


def profiles(days):
    # Same latitude/local-time quadrature for all near-polar populations.
    # Latitude samples at common 90 degree inclination, four meridians.
    drv = drivers(days,weather()[0])
    i,j,k,l = np.indices((len(days),len(HEIGHTS),4,4)).reshape(4,-1)
    dates = days.astype("datetime64[D]").astype("datetime64[s]")
    rho = pymsis.calculate(dates[i],90.*l,-67.5+45*k,HEIGHTS[j],f107s=drv[i,0],
        f107as=drv[i,1],aps=np.repeat(drv[i,2:3],7,axis=1),version=2.0)[:,0]
    log = np.log(rho.astype(float).reshape(len(days),len(HEIGHTS),-1).mean(-1))
    if not np.isfinite(log).all() or (np.diff(log,axis=1)>=0).any():
        raise ValueError("Invalid MSIS profiles")
    return log,drv


def run():
    OUT.mkdir(exist_ok=True)
    days = set()
    for name in ("original","sync"):
        for r in json.loads((BASE/f"{name}.json").read_text()):
            day = int(r["times"][-1]//86400)
            days.update(range(day,day+185))
    days = np.array(sorted(days))
    log,drv = profiles(days)
    np.savez(OUT/"profiles.npz",days=days,log=log,drv=drv)
    print(len(days),log.shape)


if __name__=="__main__":
    run()
