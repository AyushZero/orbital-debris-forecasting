"""Experimental, causal synthetic tracking. No catalogue queries or training."""
import numpy as np
import torch
from scipy.optimize import least_squares
from sgp4.api import Satrec,WGS72
from orbital_lab.engine import weights,DAY
from orbital_lab.fragmentation import integrate,profile
from research.r6_models import prefix
from research.cloud_memory import evolve

def estimate(arc,day):
    """Fit WGS72 parameters at the right endpoint, using 25 past positions over 6 h."""
    r,v=arc[-1,:3],arc[-1,3:]
    mu=398600.8
    h=np.cross(r,v)
    a=1/(2/np.linalg.norm(r)-v@v/mu)
    normal=h/np.linalg.norm(h)
    i=np.arccos(normal[2])
    node=np.arctan2(h[0],-h[1])
    x=np.array([np.cos(node),np.sin(node),0.])
    y=np.cross(normal,x)
    ecc=np.cross(v,h)/mu-r/np.linalg.norm(r)
    e=np.linalg.norm(ecc)
    if not (6400<a<10000 and e<.25 and .01<i<3.13):raise ValueError('Unsupported synthetic orbit')
    w=np.arctan2(y@ecc,x@ecc)
    f=np.arctan2(r@y,r@x)-w
    E=np.arctan2(np.sqrt(1-e*e)*np.sin(f),e+np.cos(f))
    # Nonsingular eccentricity vector and mean argument of latitude.
    guess=[i,node,ecc@x,ecc@y,w+E-e*np.sin(E),60*np.sqrt(mu/a**3),0.]
    minutes=np.arange(-360,1,15,dtype=float)
    def sat(q):
        inc,O,k,l,L,n,b=q
        arg=np.arctan2(l,k)
        s=Satrec()
        s.sgp4init(WGS72,'i',1,26000.+day,b,0.,0.,np.hypot(k,l),arg,inc,L-arg,n,O)
        return s
    def residual(q):
        s=sat(q)
        errors,p,_=s.sgp4_array(np.full(25,s.jdsatepoch),s.jdsatepochF+minutes/1440)
        if errors.any() or not np.isfinite(p).all():return np.full(75,1e6)
        return (p-arc[:,:3]).ravel()
    fit=least_squares(residual,guess,x_scale='jac',max_nfev=60,
                      bounds=([0,-10,-.4,-.4,-15,.03,-.1],[np.pi,10,.4,.4,15,.08,.1]))
    rms=np.sqrt(np.sum(fit.fun**2)/25)
    if not fit.success or rms>2 or np.any(fit.active_mask):
        raise ValueError('Daily mean-element fit failed the 2 km RMS or parameter-bound guard')
    return sat(fit.x),float(rms)

@torch.no_grad()
def predict(arcs,folds):
    # No positions after day 8 enter the feature builder or the learned forecast.
    if arcs.shape!=(8,25,6) or not np.isfinite(arcs).all():raise ValueError('Need eight complete daily arcs')
    fits=[estimate(arc,j+1) for j,arc in enumerate(arcs)]
    sats,rms=zip(*fits)
    s,x,a,_,_,ls,_=prefix(sats,[int(j*DAY*1e6) for j in range(1,9)])
    times=torch.arange(1441,dtype=torch.double)/1440
    paths={}
    clipped={}
    features=('perigee','inclination','eccentricity','sample count','initial spacing',
              'final spacing','latest drag','median drag','trend','drag difference','drag variation')
    for name in ('shared','regression','least_squares'):
        params=ls
        if name!='least_squares':
            outputs=[]
            for fold in folds:
                _,mu,sd,models=weights(fold,name=='regression')
                z=(x-mu)/sd
                if not torch.isfinite(z).all():raise ValueError('Nonfinite feature')
                if name=='shared':
                    clipped[fold]=[features[j] for j in torch.where(z.abs()>4)[1].tolist()]
                outputs.extend(m(z.clamp(-4,4),a) for m in models)
            params=torch.stack(outputs).mean(0)
        p,v,valid=evolve(s.expand(len(times),-1),times,params.expand(len(times),-1))
        if not valid.all() or not torch.isfinite(p).all() or (p.norm(dim=1)<6498.137).any():
            raise ValueError('Forecast leaves model domain')
        paths[name]=torch.cat((p,v),1).numpy()
    last=sats[-1]
    err,p,v=last.sgp4_array(np.full(len(times),last.jdsatepoch),last.jdsatepochF+times.numpy())
    paths['sgp4']=np.c_[p,v]
    if err.any():raise ValueError('SGP4 comparison outside model domain')
    return paths,rms,clipped

def followup(body,initial,density,folds):
    if body.get('kick') is None:raise ValueError('Select a newly released fragment')
    start=np.asarray(initial,dtype=float)[None]*1000
    area=np.array([body['area']])
    log=profile()+np.log(density)
    times=np.arange(1,9)[:,None]*DAY+np.arange(-24,1)[None,:]*900.
    history=integrate(start,area,times.ravel(),log,10.)[:,0]/1000
    if not np.isfinite(history).all():raise ValueError('Fragment exited before eight days of synthetic tracking')
    paths,rms,clipped=predict(history.reshape(8,25,6),folds)
    ref=integrate(history[-1:]*1000,area,np.arange(1441)*60.,log,10.)[:,0]/1000
    if not np.isfinite(ref).all():raise ValueError('Reference exits during comparison')
    return dict(id=body['id'],hours=list(range(25)),fit_rms_km=rms,clipped_features={k:len(v) for k,v in clipped.items()},
                clipped_names=clipped,
                folds=folds,source='simulated J2 and drag, days 1 through 8',
                step=60,units='km, km/s',states={k:v.tolist() for k,v in dict(paths,numerical=ref).items()},
                discrepancy_km={k:np.linalg.norm((v-ref)[::60,:3],axis=1).tolist() for k,v in paths.items()})
