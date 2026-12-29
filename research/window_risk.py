"""Short isolated conjunctions in SI. No catalogue data or fitted uncertainty.

Use a finite swept sphere as an analytically conditioned control variate.
The sampling target is exactly the legacy two-body minimum-distance event.
"""
from functools import lru_cache
import numpy as np
from scipy.special import ndtr, roots_legendre
from scipy.stats import binomtest
from research.encounter import flow, nominal, plane, validate
from research.encounter_mc import distances


@lru_cache(8)
def _nodes(n):
    return roots_legendre(n)


def _interval(lo, hi):
    # Subtract in the smaller tail when both bounds are positive.
    return np.where(lo > 0, ndtr(-lo) - ndtr(-hi), ndtr(hi) - ndtr(lo))


def _integral(mean, cov, speed, before, after, radius, n):
    # The transverse axes are independent after rotation, but the longitudinal
    # residual need not be. Cholesky avoids explicitly inverting a covariance.
    L = np.linalg.cholesky(cov)
    node, weights = _nodes(n)

    def arc(center, sigma, halfwidth):
        # x = halfwidth sin(angle). Clip negligible standard normal tails.
        a = np.arcsin(np.clip((center-10*sigma)/halfwidth, -1, 1))
        b = np.arcsin(np.clip((center+10*sigma)/halfwidth, -1, 1))
        angle = (a+b)/2 + node*(b-a)/2
        cap = halfwidth*np.cos(angle)
        z = (halfwidth*np.sin(angle)-center)/sigma
        weight = weights*(b-a)/2*cap/sigma*np.exp(-.5*z*z)/np.sqrt(2*np.pi)
        return z, cap, weight

    x, chord, wx = arc(mean[0], L[0,0], radius)
    y, cap, wy = arc(mean[1]+L[1,0]*x[:,None], L[1,1], chord[:,None])
    center = mean[2]+L[2,0]*x[:,None]+L[2,1]*y
    lo = (-speed*after-cap-center)/L[2,2]
    hi = (speed*before+cap-center)/L[2,2]
    return float(np.sum(wx[:,None]*wy*_interval(lo, hi)))


def swept_probability(position, velocity, covariance, before, after, radius):
    """Probability for Gaussian position and fixed velocity over [-before, after]."""
    r, v, c = (np.asarray(x, dtype=float) for x in (position, velocity, covariance))
    if r.shape!=(3,) or v.shape!=(3,) or c.shape!=(3,3):
        raise ValueError('Expected relative position, velocity and 3x3 covariance')
    if (not np.isfinite(np.r_[r,v,c.ravel(),before,after,radius]).all()
            or min(before,after)<0 or radius<=0 or not np.allclose(c,c.T,rtol=1e-11,atol=1e-15)
            or np.linalg.eigvalsh(c)[0]<=0):
        raise ValueError('Invalid window, radius or covariance')
    speed = np.linalg.norm(v)
    basis = plane(v)
    _, axes = np.linalg.eigh(basis@c@basis.T)
    Q = np.vstack((axes.T@basis, v/speed))
    args = Q@r, Q@c@Q.T, speed, before, after, radius
    last = None
    for order in (32,64,128,256,512):
        p = _integral(*args,order)
        if last is not None and abs(p-last)<=1e-12+1e-9*p and 0<=p<=1+1e-10:
            return dict(probability=min(1.,p),order=order,change=abs(p-last))
        last = p
    raise ArithmeticError('Swept probability did not converge')


def exact_interval(hits, n, alpha):
    interval = binomtest(int(hits),int(n)).proportion_ci(1-alpha,method='exact')
    return [float(interval.low),float(interval.high)]


def corrected_interval(control, plus, minus, n, alpha=.05):
    """Union bound over paired discordances, conditional on accurate control integral."""
    if not (0<=control<=1 and 0<=plus and 0<=minus and plus+minus<=n and n>0 and 0<alpha<1):
        raise ValueError('Invalid control or hit counts')
    a,b = exact_interval(plus,n,alpha/2)
    c,d = exact_interval(minus,n,alpha/2)
    lo, hi = max(0.,control+a-d), min(1.,control+b-c)
    if lo>hi:
        raise ArithmeticError('Incompatible control and observed counts')
    return [lo,hi]


def geometry(states, cov, duration, radius):
    base = nominal(states,cov,duration,radius)
    t = base['tca_s']
    a,b = [flow(y,duration)(t) for y in states]
    D = np.hstack((-a[6:].reshape(6,6)[:3], b[6:].reshape(6,6)[:3]))
    r,v = b[:3]-a[:3], b[3:6]-a[3:6]
    C = D@cov@D.T
    swept = swept_probability(r,v,C,t,duration-t,radius)
    return base, swept, r, v, D


def analyze(data, samples=32768, seed=514, alpha=.05):
    """Fixed sample count, unit control coefficient. Always retain the direct estimate."""
    states,cov,duration,radius = validate(data)
    if type(samples)!=int or not 1<=samples<=1000000 or not 0<alpha<1:
        raise ValueError('Invalid sample count or error level')
    base,swept,r,v,D = geometry(states,cov,duration,radius)
    t = base['tca_s']
    rng = np.random.default_rng(seed)
    L = np.linalg.cholesky(cov)
    hits = plus = minus = 0
    for start in range(0,samples,8192):
        delta = rng.standard_normal((min(8192,samples-start),12))@L.T
        miss,_ = distances(delta+states.ravel(),t,duration)
        if not np.isfinite(miss).all():
            raise ArithmeticError('Unresolved two-body trajectories')
        pos = r+delta@D.T
        offset = np.clip(-(pos@v)/(v@v),-t,duration-t)
        linear = np.linalg.norm(pos+offset[:,None]*v,axis=1)<=radius
        actual = miss<=radius
        hits += int(actual.sum())
        plus += int((actual & ~linear).sum())
        minus += int((~actual & linear).sum())
    p = swept['probability']
    raw = p+(plus-minus)/samples
    return dict(nominal=base,control=swept,samples=samples,seed=seed,
                direct_hits=hits,direct=hits/samples,actual_only=plus,linear_only=minus,
                corrected_raw=raw,corrected=float(np.clip(raw,0,1)),
                direct_interval=exact_interval(hits,samples,alpha),
                corrected_interval=corrected_interval(p,plus,minus,samples,alpha),alpha=alpha,
                scope='Isolated two-body model. Sampling intervals exclude numerical and model errors.')
