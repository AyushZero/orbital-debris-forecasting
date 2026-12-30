"""All-pairs swept screening, cubic Hermite TCA, and separate controlled risk."""
import json
from pathlib import Path
from functools import lru_cache
import numpy as np
from numba import njit
from research.encounter import analyze
from research.encounter_mc import advance

@njit(cache=True)
def shortlist(y,times,start,limit,siblings=0,sibling_start=0):
    # Chord minus an upper bound on Hermite departure. Basis maxima 4/27.
    # Tighten with the best observed endpoint, a valid upper bound per pair.
    n=y.shape[1]
    candidates=[]
    for i in range(n):
        for j in range(i):
            first=max(start,sibling_start) if i<siblings else start
            best=limit
            for k in range(first,len(times)):
                d=0.
                for z in range(3):d+=(y[k,i,z]-y[k,j,z])**2
                if d<best*best:best=np.sqrt(d)
            for k in range(first,len(times)-1):
                dt=times[k+1]-times[k]
                aa=ab=bb=de=df=0.
                for z in range(3):
                    a=y[k,i,z]-y[k,j,z]
                    b=y[k+1,i,z]-y[k+1,j,z]-a
                    aa+=a*a
                    ab+=a*b
                    bb+=b*b
                    de+=(dt*(y[k,i,z+3]-y[k,j,z+3])-b)**2
                    df+=(dt*(y[k+1,i,z+3]-y[k+1,j,z+3])-b)**2
                if not np.isfinite(aa+ab+bb+de+df):continue
                u=max(0.,min(1.,-ab/max(bb,1e-30)))
                if aa+2*u*ab+u*u*bb <= (best+4/27*(np.sqrt(de)+np.sqrt(df))+1e-8)**2:
                    candidates.append((i,j,k))
    return candidates

def interpolate(a,b,dt,u):
    r=a[:3];v=dt*a[3:]
    d=b[:3]-r
    c=3*d-2*v-dt*b[3:]
    e=v+dt*b[3:]-2*d
    return np.r_[r+u*(v+u*(c+u*e)),(v+u*(2*c+3*u*e))/dt]

def refine(a,b,dt):
    r=a[:3];v=a[3:]*dt;d=b[:3]-r
    c=3*d-2*v-dt*b[3:]
    e=v+dt*b[3:]-2*d
    # Derivative of half squared separation, in normalized time.
    roots=np.roots([3*(e@e),5*(e@c),4*(v@e)+2*(c@c),3*(r@e+v@c),v@v+2*(r@c),r@v])
    u=np.array([0.,1.]+[z.real for z in roots if abs(z.imag)<1e-7 and 0<z.real<1])
    q=u[:,None]
    dist=np.linalg.norm(r+q*(v+q*(c+q*e)),axis=1)
    k=dist.argmin()
    return float(dist[k]),float(u[k]),float(np.linalg.norm(v+u[k]*(2*c+3*u[k]*e))/dt)

def screen(y,times,limit,skip=0.,siblings=0):
    """One closest pass per pair across valid intervals. No implicit Pc."""
    if not np.all(np.diff(times)>0) or y.shape!=(len(times),y.shape[1],6) or limit<=0:
        raise ValueError('invalid sampling')
    start=int(np.searchsorted(times,skip))
    # Sibling suppression must not suppress encounters with unrelated bodies
    # when a segment ends before the ten-minute exclusion expires.
    if start>=len(times)-1 and not siblings:return []
    hits={}
    for i,j,k in shortlist(y,times,0 if siblings else start,limit,siblings,start):
        first=0 if siblings and i>=siblings else start
        dt=times[k+1]-times[k]
        miss,u,speed=refine(y[k,i]-y[k,j],y[k+1,i]-y[k+1,j],dt)
        if miss>limit or ((i,j) in hits and hits[i,j]['km']<=miss):continue
        edge=(u==0 and (k==first or not np.isfinite(y[k-1,[i,j]]).all())) or (
            u==1 and (k+2==len(times) or not np.isfinite(y[k+2,[i,j]]).all()))
        hits[i,j]=dict(i=i,j=j,km=miss,t=float(times[k]+u*dt),speed=speed,edge=bool(edge))
    return sorted(hits.values(),key=lambda x:x['km'])

def fixture(edge=False,correlation=0.,radius=.5,scale=1.):
    if not (-.95<=correlation<=.95 and .01<=radius<=100 and .1<=scale<=10):raise ValueError('invalid encounter settings')
    path=Path('examples')/('encounter_edge.json' if edge else 'encounter.json')
    data=json.loads(path.read_text())
    c=np.array(data['covariance'])*scale**2
    cross=correlation*np.linalg.cholesky(c[:6,:6])@np.linalg.cholesky(c[6:,6:]).T
    c[:6,6:]=cross
    c[6:,:6]=cross.T
    return dict(data,covariance=c.tolist(),radius_m=radius)

@lru_cache(12)
def encounter(edge,correlation,radius,scale,seed):
    data=fixture(edge,correlation,radius,scale)
    result=analyze(data,samples=32768,seed=seed)
    result['assumptions']=data
    t=np.linspace(0,data['duration_s'],241)
    y=np.stack([[advance(np.array(a),s) for a in data['states']] for s in t])/1000
    return t,y,result

def sensitivity(settings):
    """Conditional 60 s pass. One constant isotropic relative offset per draw.

    Bound continuous Hermite miss by chord miss ± maximum interpolation
    departure. This is a sensitivity experiment without estimated covariances.
    """
    from scipy.stats import binomtest
    sigma=float(settings['sigma'])
    radius=float(settings['radius'])
    epoch=float(settings['fraction'])
    seed=settings['seed']
    if not (.01<=sigma<=1e5 and .01<=radius<=100 and 0<=epoch<=1 and
            type(seed)==int and 0<=seed<=999999):raise ValueError('Invalid sensitivity inputs')
    # Four synchronized knots in km and km/s bracketing TCA.
    y=np.array(settings['relative'],float)*1000
    if y.shape!=(4,6) or not np.isfinite(y).all() or np.max(np.abs(y))>1e8:
        raise ValueError('Need four finite relative states')
    rng=np.random.default_rng(seed)
    offset=rng.normal(0,sigma,(32768,3))
    nearest=np.full(len(offset),np.inf)
    bound=0.
    t0=60*(1+epoch)
    for j in range(3):
        lo=max(t0-30,j*60)
        hi=min(t0+30,(j+1)*60)
        if hi<=lo:continue
        ts=np.linspace(lo,hi,int(np.ceil((hi-lo)*2))+1)
        arc=[interpolate(y[j],y[j+1],60,t/60-j) for t in ts]
        for a,b,dt in zip(arc,arc[1:],np.diff(ts)):
            v=b[:3]-a[:3]
            bound=max(bound,4/27*(np.linalg.norm(dt*a[3:]-v)+np.linalg.norm(dt*b[3:]-v)))
            r=offset+a[:3]
            u=np.clip(-np.sum(r*v,axis=1)/max(1e-30,v@v),0,1)
            nearest=np.minimum(nearest,np.linalg.norm(r+u[:,None]*v,axis=1))
    n=len(offset)
    hits=int(sum(nearest<=radius))
    low=int(sum(nearest<=radius-bound))
    high=int(sum(nearest<=radius+bound))
    # Bonferroni envelope for sampling error at both interpolation limits.
    ci=[binomtest(low,n).proportion_ci(.975).low,binomtest(high,n).proportion_ci(.975).high]
    return dict(samples=n,hits=hits,probability=hits/n,interval95=ci,bound_m=bound,
        lower_hits=low,upper_hits=high,inputs=settings,window_s=60,
        scope='Hypothetical constant relative offset. No velocity or catalogue covariance inference.')
