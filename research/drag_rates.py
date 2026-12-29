"""Prefix-only secular rate estimators. C is a GP-derived scale in inverse days."""
import json
from pathlib import Path
import numpy as np
import torch
from scipy.optimize import minimize
from research.cloud_memory import initial,coefficients,event,evolve
from sgp4.api import Satrec
from research.cloud_density import TAU as MEMORY
from research.cloud_phase_cycles import unwrap,TAU

NAMES=('latest','median','motion','curvature')


def slope_features(age,n,angle,rate,*,continuous=True):
    """Rates in rad/day, mean motions in rad/min. Chronological order, latest last."""
    use=age>=3
    if not use.any():return np.nan,np.nan
    # Reverse time and negate angle. Only require an unambiguous path back from the anchor.
    unwrapped,valid=unwrap(age[::-1]*86400,-angle[::-1],rate[::-1]/TAU)
    ok=use&valid[::-1]
    mask=ok if continuous else use
    motion=np.median((1-n[mask]/n[-1])/(3*age[mask])) if mask.any() else np.nan
    if not ok.any():return motion,np.nan
    # u(-d) = u(0) - rate(0)*d + 1.5*n(0)*1440*C*d^2 for constant C.
    residual=unwrapped[0]-unwrapped[::-1][ok]+rate[-1]*age[ok]
    return motion,np.median(residual/(1.5*1440*n[-1]*age[ok]**2))


def features(rows,*,continuous=True):
    pairs=[]
    arcs=[]
    for r in rows:
        times=np.asarray(r['times'])
        hist=r['history']
        if (len(times)!=len(hist) or len(hist)<2 or np.any(np.diff(times)<=0)
            or not 7<=(times[-1]-times[0])/86400<=14.001 or times[-1]>r['issue']):
            raise ValueError('Invalid drag prefix')
        begin=len(pairs)
        ts=[]
        for t,(a,b) in zip(times,hist):
            if a[2:7]!=r['id'] or b[2:7]!=r['id']:raise ValueError('Wrong object')
            if a[9:14]!=hist[-1][0][9:14] or float(b[52:63])<=6.5:continue
            pairs.append((a,b))
            ts.append(t)
        if not ts or ts[-1]!=times[-1]:raise ValueError('Unsupported anchor')
        arcs.append((slice(begin,len(pairs)),(times[-1]-np.array(ts))/86400))
    s=initial(pairs)
    md,wd,*_=coefficients(s)
    rate=((md+wd)*1440).numpy()
    u=(s[:,3]+s[:,4]).numpy()
    n=s[:,5].numpy()
    b=s[:,7].numpy()
    last=s[[sl.stop-1 for sl,_ in arcs]]
    unit=last.clone()
    unit[:,7]=1
    response=(coefficients(unit)[7]*1440).numpy()
    if not np.all(response>0):raise ValueError('Unsupported drag response')
    x=[]
    for (sl,age),gain in zip(arcs,response):
        motion,curvature=slope_features(age,n[sl],u[sl],rate[sl],continuous=continuous)
        latest=b[sl][-1]*gain
        median=np.median(b[sl])*gain
        x.append([latest,median,motion,curvature])
    raw=np.asarray(x)
    positive=np.maximum(raw,0)
    x=np.where(np.isfinite(positive),positive,positive[:,1:2])
    if not np.isfinite(x).all():raise ValueError('Nonfinite basis')
    return last,x,raw


def fractions(d):
    """Fraction of initial rate in average rate and time-weighted phase rate."""
    t=np.asarray(d)/MEMORY
    if not (t>0).all():raise ValueError('Expected positive elapsed days')
    return -np.expm1(-t)/t,2*(t+np.expm1(-t))/t**2


def objective_data(frame,x,two):
    j=frame.row.to_numpy()
    basis=x[j]
    weights=1/frame.groupby(['family','h']).row.transform('size').to_numpy()
    blocks=[]
    for key,frac in zip(['motion_c','phase_c'],fractions(frame.days)):
        y=frame[key].to_numpy()
        ok=np.isfinite(y)
        a=frac[:,None]
        design=np.hstack([basis*a,basis*(1-a)]) if two else basis
        # One common input scale for both proxies, with a floor for quiet arcs.
        scale=np.median(basis,axis=1)+1e-7
        blocks.append((design[ok]/scale[ok,None],y[ok]/scale[ok],weights[ok]))
    A,y,w=map(np.concatenate,zip(*blocks))
    return A,y,w/w.sum()


def loss(w,A,y,p):
    residual=A@w-y
    smooth=np.hypot(residual,.05)
    return p@(smooth-.05), A.T@(p*residual/smooth)


def fit(frame,x,two):
    data=objective_data(frame,x,two)
    unit=np.kron(np.eye(1+int(two)),np.ones((1,len(NAMES))))
    ans=minimize(loss,np.full(unit.shape[1],1/len(NAMES)),args=data,jac=True,
        method='SLSQP',bounds=[(0,1)]*unit.shape[1],options={'ftol':1e-11,'maxiter':200},
        constraints={'type':'eq','fun':lambda w:unit@w-1,'jac':lambda w:unit})
    if not ans.success:raise RuntimeError(ans.message)
    return ans.x


def predict(x,w):
    w=np.asarray(w).reshape(-1,len(NAMES))
    if len(w) not in (1,2) or (w<0).any() or not np.allclose(w.sum(1),1):
        raise ValueError('Expected one or two convex mixtures')
    return torch.tensor(np.column_stack([x@w[0],x@w[-1],np.full(len(x),MEMORY)]),dtype=torch.double)


@torch.no_grad()
def prefix_parameters(rows,source,model='dynamic'):
    """Checked, family-excluded inputs shared by the two secular integrators."""
    if not rows or model not in ('constant','dynamic'):
        raise ValueError('Expected development prefixes and a registered model')
    for r in rows:
        if r['cloud'] not in ('cosmos1408','fengyun','iridium','cosmos2251'):
            raise ValueError('Unsupported development family')
        if not r['times'] or not 0<=r['issue']-r['times'][-1]<=86400:
            raise ValueError('Invalid issue')
        for t,p in zip(r['times'],r['history'],strict=True):
            sat=Satrec.twoline2rv(*p)
            if not abs((sat.jdsatepoch-2440587.5+sat.jdsatepochF)*86400-t)<.001:
                raise ValueError('Inconsistent observation epoch')
    families=np.array([event(r['cloud']) for r in rows])
    archives={h:json.loads((Path(source)/(h+'.json')).read_text()) for h in np.unique(families)}
    flags={a.get('continuous',False) for a in archives.values()}
    if len(flags)!=1:raise ValueError('Mixed preprocessing versions')
    s,x,_=features(rows,continuous=flags.pop())
    z=torch.empty((len(rows),3),dtype=torch.double)
    for held in np.unique(families):
        k=np.flatnonzero(families==held)
        archive=archives[held]
        if tuple(archive['basis'])!=NAMES or not set(archive['train_ids']).isdisjoint(rows[i]['id'] for i in k):
            raise ValueError('Incompatible basis or overlapping training IDs')
        z[k]=predict(x[k],archive['weights'][model])
    return s,z


@torch.no_grad()
def forecast(rows,lead_days,source,model='dynamic'):
    """Held-family research benchmark. Lead is measured from issue, output TEME km, km/s, validity."""
    lead=np.broadcast_to(np.asarray(lead_days,dtype=float),(len(rows),))
    if not np.all((lead>0)&(lead<=181)):
        raise ValueError('Forecast outside development range')
    s,z=prefix_parameters(rows,source,model)
    d=lead+np.array([(r['issue']-r['times'][-1])/86400 for r in rows])
    return evolve(s,torch.from_numpy(d),z)
