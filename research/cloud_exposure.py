"""Orbit-averaged research exposure, TEME km and s. Outputs are counts, never Pc."""
import numpy as np
from numba import njit
from research.native_elements import R

MU=398600.8
RADII=np.array([50.,150.,300.])


def probes():
    return np.array([(alt,i,node,phase) for alt in [400,550,800,1000] for i in [53,82,98]
                     for node in [0,45,90,135] for phase in [0,90,180,270]],float)


def plane(inc,node):
    i,o=np.deg2rad([inc,node])
    return np.array([[np.cos(o),np.sin(o),0.],[-np.sin(o)*np.cos(i),np.cos(o)*np.cos(i),np.sin(i)]])


def circle(t,probe):
    h,i,o,phase=probe
    r=R+h
    theta=np.sqrt(MU/r**3)*t+np.deg2rad(phase)
    return r*np.column_stack((np.cos(theta),np.sin(theta)))@plane(i,o)


def period(height):
    return 2*np.pi*np.sqrt((R+height)**3/MU)


@njit(cache=True)
def segment(a,b,c,r):
    # Integrate indicator for |x + u dx|^2 <= r^2 over a normalized chord.
    # a=dx.dx, b=x.dx, c=x.x
    if a<=1e-20:
        return 1. if c<=r*r else 0.
    det=b*b-a*(c-r*r)
    if det<=0:
        return 0.
    root=np.sqrt(det)
    return max(0.,min(1.,(-b+root)/a)-max(0.,(-b-root)/a))


@njit(cache=True)
def swept(t,y,path,radii,half):
    n=y.shape[0]
    result=np.zeros((n,len(radii)))
    for k in range(n):
        for j in range(len(t)-1):
            start=max(t[j],-half)
            end=min(t[j+1],half)
            if end<=start:
                continue
            left=(start-t[j])/(t[j+1]-t[j])
            width=(end-start)/(t[j+1]-t[j])
            a=b=c=0.
            for l in range(3):
                x=y[k,j,l]-path[j,l]
                v=(y[k,j+1,l]-path[j+1,l])-x
                x+=left*v
                v*=width
                a+=v*v
                b+=x*v
                c+=x*x
            u=min(1.,max(0.,-b/max(a,1e-30)))
            if c+u*(2*b+u*a)>radii[-1]**2:
                continue
            for q in range(len(radii)):
                result[k,q]+=(end-start)*segment(a,b,c,radii[q])/(2*half)
    return result


@njit(cache=True)
def uniform(y,weights,basis,r,radii):
    # Exact fraction of a circular probe track inside the ball about a fixed point.
    out=np.zeros((y.shape[0],len(radii)))
    for k in range(y.shape[0]):
        for j in range(y.shape[1]):
            w=weights[k,j]
            if w==0:
                continue
            a=b=d=0.
            for l in range(3):
                x=y[k,j,l]
                a+=x*basis[0,l]
                b+=x*basis[1,l]
                d+=x*x
            amp=2*r*np.sqrt(a*a+b*b)
            if d+r*r-amp>radii[-1]**2:
                continue
            for q in range(len(radii)):
                z=d+r*r-radii[q]**2
                if z<=-amp:
                    out[k,q]+=w
                elif z<amp:
                    out[k,q]+=w*np.arccos(z/amp)/np.pi
    return out


def ellipse(state,n):
    """Eccentric-anomaly quadrature weighted by dM/dE. Fixed osculating plane."""
    x,v=state[:,:3],state[:,3:]
    r=np.linalg.norm(x,axis=1)
    h=np.cross(x,v)
    hnorm=np.linalg.norm(h,axis=1)
    if np.any(r<=0) or np.any(hnorm<=0):
        raise ValueError('Degenerate orbit')
    a=1/(2/r-(v*v).sum(1)/MU)
    ev=np.cross(v,h)/MU-x/r[:,None]
    e=np.linalg.norm(ev,axis=1)
    if (e>=1).any() or not np.isfinite(a).all():
        raise ValueError('Bound orbits required')
    u=x/r[:,None]
    m=e>1e-10
    u[m]=ev[m]/e[m,None]
    w=np.cross(h/hnorm[:,None],u)
    theta=(np.arange(n)+.5)*2*np.pi/n
    c,s=np.cos(theta),np.sin(theta)
    p=a[:,None]*(c-e[:,None])
    q=(a*np.sqrt(1-e**2))[:,None]*s
    return p[:,:,None]*u[:,None,:]+q[:,:,None]*w[:,None,:],(1-e[:,None]*c)/n


def exposure(times,states,targets=None,radii=RADII,n=512):
    """Return per-probe, per-object, per-radius residence fractions before weighting.

    Input shape (time, object, 6), centered on the forecast epoch. Supply complete
    finite arcs. Caller must account separately for missing objects and exits.
    """
    t=np.asarray(times,float)
    s=np.asarray(states,float)
    targets=probes() if targets is None else np.asarray(targets,float)
    radii=np.asarray(radii,float)
    if (t.ndim!=1 or len(t)<3 or not np.isfinite(t).all() or not np.all(np.diff(t)>0)
        or not np.any(t==0) or s.ndim!=3 or s.shape!=(len(t),s.shape[1],6) or not s.shape[1]
        or not np.isfinite(s).all() or targets.ndim!=2 or targets.shape[1]!=4 or not len(targets)
        or not np.isfinite(targets).all() or (targets[:,0]<=0).any() or radii.ndim!=1
        or not len(radii) or not np.isfinite(radii).all() or not np.all(np.diff(radii)>0)
        or radii[0]<=0 or not isinstance(n,int) or n<16):
        raise ValueError('Invalid exposure inputs')
    if max(period(targets[:,0]))/2>min(-t[0],t[-1]):
        raise ValueError('Need a full orbit centered at zero')
    y=np.ascontiguousarray(s.transpose(1,0,2)[:,:,:3])
    ring,wt=ellipse(s[np.searchsorted(t,0)],n)
    point=[]
    random=[]
    mixed=[]
    cache={}
    for target in targets:
        h,i,o,_=target
        half=period(h)/2
        key=h,i,o
        if key not in cache:
            # Trapezoid integration using the clipped interval midpoint weights.
            widths=np.diff(np.clip(t,-half,half))
            tw=(np.r_[widths,0]+np.r_[0,widths])/(4*half)
            basis=plane(i,o)
            cache[key]=(uniform(y,np.broadcast_to(tw,y.shape[:2]),basis,R+h,radii),
                        uniform(ring,wt,basis,R+h,radii))
        point.append(swept(t,y,circle(t,target),radii,half))
        random.append(cache[key][0])
        mixed.append(cache[key][1])
    return dict(fixed=np.array(point),random_target=np.array(random),mixed=np.array(mixed))


def counts(fractions,survival=None):
    """Marginal survival weighting conditional on the supplied arcs, no independence claim."""
    x=np.asarray(fractions,float)
    if x.ndim!=3 or not np.isfinite(x).all() or x.min()<0 or x.max()>1+1e-10:
        raise ValueError('Invalid residence fractions')
    if survival is None:
        return x.sum(axis=1)
    p=np.asarray(survival,float)
    if p.shape!=(x.shape[1],) or not np.isfinite(p).all() or (p<0).any() or (p>1).any():
        raise ValueError('Invalid survival weights')
    return np.einsum('por,o->pr',x,p)


def mixed_exposure(states,targets=None,radii=RADII,n=512):
    """Low-cost phase-averaged forecast from center states only, without truth.

    Each row is one bound TEME state in km and km/s. Target rows specify
    altitude km, inclination, node and phase in degrees. Phase averages out.
    Returns [probe, object, radius] conditional residence fractions.
    """
    states=np.asarray(states,float)
    targets=probes() if targets is None else np.asarray(targets,float)
    radii=np.asarray(radii,float)
    if (states.ndim!=2 or states.shape[1]!=6 or not len(states) or not np.isfinite(states).all()
        or targets.ndim!=2 or targets.shape[1]!=4 or not len(targets)
        or not np.isfinite(targets).all() or (targets[:,0]<=0).any()
        or radii.ndim!=1 or not len(radii) or not np.isfinite(radii).all()
        or radii[0]<=0 or not np.all(np.diff(radii)>0) or not isinstance(n,int) or n<16):
        raise ValueError('Invalid center states or geometry')
    ring,wt=ellipse(states,n)
    cache={}
    for h,i,o,_ in targets:
        if (h,i,o) not in cache:
            cache[h,i,o]=uniform(ring,wt,plane(i,o),R+h,radii)
    return np.stack([cache[h,i,o] for h,i,o,_ in targets])
