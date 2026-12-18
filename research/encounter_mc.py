"""Elliptic two-body paths for short, isolated encounter simulations."""
import numpy as np
from numba import njit
from debris.model import MU,R


@njit(cache=True)
def advance(y,t):
    r,v = y[:3],y[3:]
    d = np.sqrt(r@r)
    inv_a = 2/d-(v@v)/MU
    if inv_a<=0:
        return np.full(6,np.nan)
    a = 1/inv_a
    n = np.sqrt(MU/a**3)
    c,s = 1-d/a,(r@v)/np.sqrt(MU*a)
    e = np.sqrt(c*c+s*s)
    if e>=.2 or a*(1-e)<=R:
        return np.full(6,np.nan)
    E = n*t
    for i in range(10):
        step = (E-c*np.sin(E)+s*(1-np.cos(E))-n*t)/(1-c*np.cos(E)+s*np.sin(E))
        E -= step
        if abs(step)<1e-14:
            break
    else:
        return np.full(6,np.nan)
    out = np.empty(6)
    out[:3] = (1-a/d*(1-np.cos(E)))*r+(t-(E-np.sin(E))/n)*v
    end = np.sqrt(out[:3]@out[:3])
    out[3:] = -np.sqrt(MU*a)*np.sin(E)/(d*end)*r+(1-a/end*(1-np.cos(E)))*v
    return out


@njit(cache=True)
def minimum(pair,initial,duration):
    a,b = pair[:6],pair[6:]
    t = initial
    for _ in range(12):
        p,q = advance(a,t),advance(b,t)
        r,v = q[:3]-p[:3],q[3:]-p[3:]
        acc = MU*(p[:3]/np.linalg.norm(p[:3])**3-q[:3]/np.linalg.norm(q[:3])**3)
        curvature = v@v+r@acc
        if not np.isfinite(curvature) or curvature<=0:
            return np.nan,np.nan
        nxt = max(0.,min(duration,t-r@v/curvature))
        if abs(nxt-t)<1e-8:
            break
        t = nxt
    else:
        return np.nan,np.nan
    best = np.linalg.norm(r)
    for boundary in (0.,duration):
        sep = np.linalg.norm(advance(a,boundary)[:3]-advance(b,boundary)[:3])
        if sep<best:
            best,t = sep,boundary
    return best,t


@njit(cache=True)
def distances(pairs,initial,duration):
    values,times = np.empty(len(pairs)),np.empty(len(pairs))
    for i in range(len(pairs)):
        values[i],times[i] = minimum(pairs[i],initial,duration)
    return values,times
