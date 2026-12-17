"""Exploratory check only. Assumes common RTN axes and spans as diameters."""
import csv
import sys
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar
from scipy.special import log_ndtr


def covariance(row, prefix):
    s = np.array([float(row[prefix+"sigma_"+a]) for a in "rtn"])
    a, b, c = [float(row[prefix+k]) for k in ("ct_r", "cn_r", "cn_t")]
    cov = np.outer(s, s)*np.array([[1,a,b],[a,1,c],[b,c,1]])
    if not np.isfinite(cov).all() or min(s) <= 0:
        raise ValueError("invalid sigma")
    np.linalg.cholesky(cov)
    return cov


def log_probability(r, v, cov, radius):
    if not np.isfinite([*r, *v, radius]).all() or np.linalg.norm(v) == 0 or radius <= 0:
        raise ValueError("invalid geometry")
    plane = np.linalg.svd(np.asarray(v)[None, :])[2][1:]
    eig, axes = np.linalg.eigh(plane @ cov @ plane.T)
    if min(eig) <= 0:
        raise ValueError("non-positive covariance")
    sx, sy = np.sqrt(eig)
    mx, my = abs(axes.T @ plane @ r)

    def log_integrand(z):
        x = mx+sx*z
        y = np.sqrt(max(0., (radius-x)*(radius+x)))
        if y == 0:
            return -np.inf
        upper = log_ndtr((y-my)/sy)
        lower = log_ndtr((-y-my)/sy)
        if upper == lower:
            return -np.inf
        return -z*z/2-.5*np.log(2*np.pi)+upper+np.log(-np.expm1(lower-upper))

    lo, hi = (-radius-mx)/sx, (radius-mx)/sx
    # Search in disk coordinates to avoid a relative position tolerance in the far tail.
    center, width = -mx/sx, radius/sx
    mode = minimize_scalar(lambda u: -log_integrand(center+width*u),
                           bounds=(-1.,1.),method="bounded",options={"xatol":1e-12})
    peak = center+width*mode.x
    log_peak = log_integrand(peak)
    if not np.isfinite(log_peak):
        raise ValueError("unresolved log probability")
    # The integrand is log-concave. Limit the interval to 55 log units below its mode.
    def threshold(z):
        return log_integrand(z)-log_peak+55.
    if threshold(lo) < 0:
        lo = brentq(threshold, lo, peak)
    if threshold(hi) < 0:
        hi = brentq(threshold, peak, hi)
    scaled = quad(lambda z: np.exp(log_integrand(z)-log_peak), lo, hi,
                  epsabs=1e-11, epsrel=1e-8, points=[peak])[0]
    if not scaled > 0:
        raise ValueError("unresolved log probability")
    return min(0., log_peak+np.log(scaled))


def probability(r, v, cov, radius):
    return np.exp(log_probability(r,v,cov,radius))


def check(path, out):
    latest = {}
    with path.open(encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        print(len(reader.fieldnames), reader.fieldnames)
        for row in reader:
            key = row["event_id"]
            dt = float(row["time_to_tca"])
            if dt >= 0 and (key not in latest or dt < latest[key][0]):
                latest[key] = dt, row
    errors = []
    out.parent.mkdir(exist_ok=True, parents=True)
    with out.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["event_id","days","esa_log10","approx_log10","status"])
        for key, (dt, row) in latest.items():
            try:
                r, v = [np.array([float(row[f"relative_{q}_{a}"]) for a in "rtn"])
                        for q in ("position", "velocity")]
                cov = covariance(row,"t_")+covariance(row,"c_")
                radius = (float(row["t_span"])+float(row["c_span"]))/2
                ref = float(row["risk"])
                if not np.isfinite(ref) or ref > 0:
                    raise ValueError("invalid reference risk")
                pred = log_probability(r, v, cov, radius)/np.log(10)
                errors.append(abs(pred-ref))
                writer.writerow([key,dt,ref,pred,"approx_common_axes"])
            except (ValueError, np.linalg.LinAlgError) as exc:
                writer.writerow([key,dt,row["risk"],"",str(exc)])
    print("paired", len(errors), "events", len(latest), "median absolute log10 error",
          np.median(errors) if errors else None)


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path("results/esa.csv"))
