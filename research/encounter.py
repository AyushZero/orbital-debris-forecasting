"""Controlled two-body encounter calculation, SI units. No catalogue inputs."""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.special import ndtr
from scipy.stats import binomtest
from debris.model import MU, R
from research.s06_encounter import closest


def validate(data):
    states = np.asarray(data["states"],float)
    cov = np.asarray(data["covariance"],float)
    duration = float(data["duration_s"])
    radius = float(data["radius_m"])
    if states.shape!=(2,6) or not np.isfinite(states).all():
        raise ValueError("Expected two finite Cartesian position and velocity states")
    if not 0<duration<=300 or not 0<radius<np.inf:
        raise ValueError("Use positive radius and a window up to 300 seconds")
    if cov.shape!=(12,12) or not np.isfinite(cov).all() or not np.allclose(cov,cov.T,rtol=1e-11,atol=1e-15):
        raise ValueError("Provide symmetric 12 by 12 joint covariance")
    if np.linalg.eigvalsh(cov).min()<=0:
        raise ValueError("Joint covariance must be positive definite")
    for y in states:
        r,v = y[:3],y[3:]
        d = np.linalg.norm(r)
        if d<=R:
            raise ValueError("Initial position inside Earth")
        e = np.linalg.norm(np.cross(v,np.cross(r,v))/MU-r/d)
        if e>=.2 or (1-e)/(2/d-v@v/MU)<=R:
            raise ValueError("Controlled model requires low eccentricity and perigee above Earth")
    return states,cov,duration,radius


def flow(y,duration):
    def rhs(t,z):
        r = z[:3]
        d = np.linalg.norm(r)
        A = np.zeros((6,6))
        A[:3,3:] = np.eye(3)
        A[3:,:3] = MU/d**3*(3*np.outer(r,r)/d**2-np.eye(3))
        return np.r_[z[3:6],-MU*r/d**3,(A@z[6:].reshape(6,6)).ravel()]
    sol = solve_ivp(rhs,(0.,duration),np.r_[y,np.eye(6).ravel()],method="DOP853",
                    dense_output=True,rtol=1e-12,atol=1e-13)
    if not sol.success:
        raise ArithmeticError(sol.message)
    return sol.sol


def plane(v):
    speed = np.linalg.norm(v)
    if speed<1e-6:
        raise ValueError("No stable encounter direction")
    n = v/speed
    e = np.cross(n,np.eye(3)[np.argmin(abs(n))])
    e /= np.linalg.norm(e)
    return np.stack([e,np.cross(n,e)])


def disk(mean,cov,radius):
    """Integrate along the narrow principal axis using standardized coordinates."""
    var,axes = np.linalg.eigh(cov)
    if var.min()<=0 or radius<=0:
        raise ValueError("Positive variance and radius required")
    a,b = abs(axes.T@mean)
    sx,sy = np.sqrt(var)
    lo,hi = max(-38.,(-radius-a)/sx),min(38.,(radius-a)/sx)
    if lo>=hi:
        return 0.
    def pdf(z):
        height = np.sqrt(max(0.,radius**2-(a+sx*z)**2))
        return np.exp(-.5*z*z)/np.sqrt(2*np.pi)*(ndtr((height-b)/sy)-ndtr((-height-b)/sy))
    prob,err = quad(pdf,lo,hi,epsabs=1e-14,epsrel=1e-11,limit=200,
                    points=[v for v in (-8.,-4.,0.,4.,8.) if lo<v<hi])
    if err>1e-9 or not np.isfinite(prob):
        raise ArithmeticError("Disk integral failed to converge")
    return float(np.clip(prob,0,1))


def nominal(states,cov,duration,radius):
    f,g = [flow(y,duration) for y in states]
    def relative(t):
        return g(t)[:6]-f(t)[:6]
    grid = np.linspace(0.,duration,int(np.ceil(duration/60))+1)
    _,(miss,t) = closest(relative,grid)
    z = relative(t)
    v = z[3:]
    speed = np.linalg.norm(v)
    B = plane(v)
    D = np.hstack([-f(t)[6:].reshape(6,6),g(t)[6:].reshape(6,6)])
    C = D@cov@D.T
    proj = B@C[:3,:3]@B.T
    p = disk(B@z[:3],proj,radius)
    sigma_t = np.sqrt(v@C[:3,:3]@v)/speed**2
    ratio = np.sqrt(np.linalg.eigvalsh(C[3:,3:]).max())/speed
    flags = []
    if min(t,duration-t)<=5*sigma_t:
        flags.append("window_edge")
    if ratio>.01:
        flags.append("velocity_uncertainty")
    return dict(tca_s=float(t),miss_m=float(miss),speed_m_s=float(speed),
                timing_sd_s=float(sigma_t),velocity_sd_ratio=float(ratio),
                plane_mean_m=(B@z[:3]).tolist(),plane_covariance_m2=proj.tolist(),
                plane_probability=p,plane_warnings=flags)


def simulate(states,cov,duration,radius,tca,samples,seed):
    from research.encounter_mc import distances
    if not isinstance(samples,int) or not 1<=samples<=1000000:
        raise ValueError("Use 1 to 1000000 samples")
    rng = np.random.default_rng(seed)
    L = np.linalg.cholesky(cov)
    hits = edges = failures = 0
    for start in range(0,samples,8192):
        draws = rng.standard_normal((min(8192,samples-start),12))@L.T+states.ravel()
        ranges,times = distances(draws,tca,duration)
        failures += int(sum(~np.isfinite(ranges)))
        hits += int(sum(ranges<=radius))
        edges += int(sum((times==0)|(times==duration)))
    if failures:
        raise ArithmeticError(f"{failures} of {samples} sampled trajectories unresolved")
    ci = binomtest(hits,samples).proportion_ci(method="exact")
    return dict(samples=samples,seed=seed,hits=hits,edge_minima=edges,failures=failures,
                probability=hits/samples,interval95=[float(ci.low),float(ci.high)])


def analyze(data,samples=65536,seed=2424):
    args = validate(data)
    result = nominal(*args)
    result["finite_window"] = simulate(*args,result["tca_s"],samples,seed)
    result["scope"] = "Synthetic two-body encounter. Interval covers sampling error only."
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("--samples",type=int,default=65536)
    parser.add_argument("--seed",type=int,default=2424)
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8-sig"))
    print(json.dumps(analyze(data,args.samples,args.seed),indent=2,allow_nan=False))


if __name__=="__main__":
    main()
