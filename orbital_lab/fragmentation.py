"""Controlled large-fragment releases and selected-cloud spread calibration.

Johnson et al. EVOLVE 4.0 eqs. 9, 11 and 12. Conditional on count, mass
and energy, not a prediction of fragment yield or an impact reconstruction.
"""
from functools import lru_cache
import hashlib
import numpy as np
from numba import njit
from debris.model import MU,R,J2
from research.cloud_area_synthetic import draw
from research.cloud_area import mixture
from research.cloud_atmosphere import profiles
from research.native_elements import initial
from orbital_lab.engine import records,PORTABLE,demo_inputs,EVIDENCE

def spread(x):
    return float(np.subtract(*np.percentile(x,[75,25])))

@lru_cache(None)
def calibration(parent):
    """Observed spread in tangential-speed equivalents from first catalogued mean axes."""
    if PORTABLE:return demo_inputs()['calibration'][parent].copy()
    rows=[r for r in records('original') if r['cloud']==parent]
    axes=initial([r['history'][0] for r in rows])[:,6].numpy()*6378135.
    fit=np.array([hashlib.sha256(('spread-'+r['id']).encode()).digest()[0]<192 for r in rows])
    a=np.median(axes[fit])
    # First order differential of specific energy about a circular orbit.
    dv=(axes-a)*np.sqrt(MU/a)/(2*a)
    return dict(fit=int(fit.sum()),check=int((~fit).sum()),fit_iqr=spread(dv[fit]),
                check_iqr=spread(dv[~fit]),reference_km=a/1000)

def yield_law(mass,projectile=None,speed=None,scale=1.):
    """NASA ODQN 15(4), cumulative number differenced over the resolved size band."""
    if projectile is None:
        return dict(regime='explosion',expected=6*scale*(.11**-1.6-2**-1.6),
                    explosion_scale=scale)
    small,large=sorted((mass,projectile))
    specific=.5*small*speed**2/large/1000  # J/g
    catastrophic=specific>=40
    effective=large+small if catastrophic else small*(speed/1000)**2
    return dict(regime='catastrophic' if catastrophic else 'partial',
                specific_J_g=specific,effective_kg=effective,
                expected=.1*effective**.75*(.11**-1.71-2**-1.71))

def release(seed,count,mass,energy,parent=None,law=None):
    if not 1<=count<=256 or not np.isfinite([mass,energy]).all() or min(mass,energy)<=0:
        raise ValueError('Invalid packet budget')
    rng=np.random.default_rng(seed)
    limit=count
    budget=mass
    if law:
        count=min(limit,int(np.floor(law['expected']+.5)))
        if law['regime']=='partial':budget=min(budget,law['effective_kg'])
    for attempt in range(201):
        if law and attempt and attempt%25==0:count//=2
        if not count:
            length=area=m=np.zeros(0)
            break
        if law and law['regime']=='explosion':
            length=(.11**-1.6+rng.random(count)*(2**-1.6-.11**-1.6))**(-1/1.6)
            w,a,b,p,s=mixture(length)
            first=rng.random(count)<w
            area=10**rng.normal(np.where(first,a,p),np.where(first,b,s))
        else:length,area=draw(rng,count)
        section=.556945*length**2.0047077
        m=section/area
        if m.sum()<=budget:break
    else:raise ValueError('Mass budget too low for this fragment count')
    direction=rng.normal(size=(count,3))
    direction/=np.linalg.norm(direction,axis=1)[:,None]
    slope,offset=(.2,1.85) if law and law['regime']=='explosion' else (.9,2.9)
    speed=10**rng.normal(slope*np.log10(area)+offset,.4)
    dv=direction*speed[:,None]
    if count:dv-=np.average(dv,weights=m,axis=0)
    # Unresolved material co-moves with the centre of mass. No hidden momentum.
    along=np.array([0.,np.cos(np.deg2rad(53)),np.sin(np.deg2rad(53))])
    base=spread(dv@along) if count else 0.
    transfer=parent.split(':',1)[1] if parent and parent.startswith('transfer:') else None
    if transfer and (law or transfer not in EVIDENCE['transfer']):
        raise ValueError('Transfer scaling is available only for controlled collision releases')
    target=calibration(parent) if parent and not transfer else None
    scale=EVIDENCE['transfer'][transfer] if transfer else target['fit_iqr']/base if target else 1.
    requested=.5*np.sum(m[:,None]*(dv*scale)**2)
    factor=min(1.,np.sqrt(energy/requested)) if requested else 1.
    dv*=factor*scale
    info=dict(mass_kg=mass,residual_kg=mass-m.sum(),fragment_kg=m.sum(),
              momentum_residual=float(np.linalg.norm(m@dv)),energy_budget_J=energy,
              kinetic_J=float(.5*np.sum(m[:,None]*dv**2)),energy_limited=bool(factor<1),
              mass_rejections=attempt,scale=scale*factor,base_iqr=base,actual_iqr=spread(dv@along) if count else 0.,
              target=target,rms_m_s=np.sqrt(np.average((dv*dv).sum(1),weights=m)) if count else 0.)
    if transfer:info['transfer']=dict(excluded=transfer,requested=scale,source=EVIDENCE['release'])
    if law:info['law']=dict(law,limit=limit,resolved=count)
    return m,length,area,dv,info

@njit(cache=True)
def rhs(y,area,logrho):
    x,b,z,v,w,u=y
    r=np.sqrt(x*x+b*b+z*z)
    k=(r-R-100000.)/25000.
    k=max(0.,min(k,len(logrho)-1.000000001))
    j=int(k)
    rho=np.exp(logrho[j]+(k-j)*(logrho[j+1]-logrho[j]))
    vx,vy=v+7.292115e-5*b,w-7.292115e-5*x
    drag=-1.1*area*rho*np.sqrt(vx*vx+vy*vy+u*u)
    g=-MU/r**3
    q=1.5*J2*MU*R**2/r**5
    f=g+q*(5*(z/r)**2-1)
    return np.array([v,w,u,x*f+drag*vx,b*f+drag*vy,z*(f-2*q)+drag*u])

@njit(cache=True)
def integrate(start,areas,times,profile,step):
    """SI Cartesian RK4. Terminate at first step below 120 km."""
    out=np.full((len(times),len(start),6),np.nan)
    for i in range(len(start)):
        t=0.
        y=start[i].copy()
        stop=False
        for j,end in enumerate(times):
            while t<end:
                d=min(step,end-t)
                a=rhs(y,areas[i],profile)
                b=rhs(y+.5*d*a,areas[i],profile)
                c=rhs(y+.5*d*b,areas[i],profile)
                e=rhs(y+d*c,areas[i],profile)
                y+=d*(a+2*b+2*c+e)/6
                t+=d
                if np.sqrt(y[:3]@y[:3])<R+120000:
                    stop=True
                    break
            if stop:break
            out[j,i]=y
    return out

def orbit(alt):
    r=R+alt*1000
    i=np.deg2rad(53)
    return np.r_[r,0.,0.,np.sqrt(MU/r)*np.array([0.,np.cos(i),np.sin(i)])]

@lru_cache(None)
def profile():
    if PORTABLE:return np.array(demo_inputs()['profile'])
    return profiles(np.array([int(np.datetime64('2021-12-15').astype(int))]))[0][0]

def fleet(config,times):
    """Controlled intact test satellites. Circular initial states, SI integration."""
    rng=np.random.default_rng(config['seed'])
    n=config['count']
    node,phase=rng.uniform(0,2*np.pi,(2,n))
    inc=rng.uniform(.3,1.8,n)
    radius=R+1000*rng.uniform(350,900,n)
    a=np.stack([np.cos(node),np.sin(node),np.zeros(n)],axis=1)
    b=np.stack([-np.sin(node)*np.cos(inc),np.cos(node)*np.cos(inc),np.sin(inc)],axis=1)
    cos,sin=np.cos(phase[:,None]),np.sin(phase[:,None])
    rv=np.c_[(cos*a+sin*b)*radius[:,None],(cos*b-sin*a)*np.sqrt(MU/radius[:,None])]
    area=np.full(n,.01)
    y=integrate(rv,area,times,profile(),10.)/1000
    return y,[dict(id=f'SAT-{i+1:03}',area=area[i]) for i in range(n)]

def simulate(config,times,step=10.,initial=None,law=None):
    c=config
    m,l,area,dv,info=release(c['seed'],c['count'],c['mass'],c['energy'],c['calibration'],law)
    y=np.tile(orbit(c['altitude']) if initial is None else initial,(len(m),1))
    y[:,3:]+=dv
    states=integrate(y,area,times,profile()+np.log(c['density']),step)/1000
    info['above_profile']=bool(np.any(np.linalg.norm(states[:,:,:3],axis=2)>R/1000+1100))
    details=[dict(id=f'F-{i+1:03}',mass=m[i],length=l[i],area=area[i],
                  kick=np.linalg.norm(dv[i]),dv=dv[i].tolist()) for i in range(len(m))]
    if law:
        for o in details:o['radius_m']=float(np.sqrt(o['mass']*o['area']/np.pi))
        if law['regime']=='partial' or not details:
            # One bulk residue at the barycentric velocity, using the target A/m proxy.
            residual=info['residual_kg']
            if residual>0:
                ratio=law.get('target_area',.01)
                body=integrate(initial[None],np.array([ratio]),times,profile()+np.log(c['density']),step)/1000
                states=np.concatenate((states,body),axis=1)
                details.append(dict(id='Remnant',mass=residual,area=ratio,
                                    radius_m=np.sqrt(residual*ratio/np.pi),remnant=True))
    return states,details,info

def impact(state,mass,impactor,angle):
    """Hypothetical equal-speed projectile in the velocity / orbit-normal plane."""
    v=state[3:]
    normal=np.cross(state[:3],v)
    if np.linalg.norm(normal)<1.:raise ValueError('Degenerate target state')
    normal/=np.linalg.norm(normal)
    phi=np.deg2rad(angle)
    projectile=v*np.cos(phi)+np.linalg.norm(v)*normal*np.sin(phi)
    relative=np.linalg.norm(projectile-v)
    total=mass+impactor
    center=state.copy()
    center[3:]=(mass*v+impactor*projectile)/total
    return center,dict(projectile_m_s=projectile.tolist(),relative_m_s=relative,
                       available_J=.5*(mass/total)*impactor*relative**2)

def reconstruct_demo(seed=7,noise=10.):
    """Synthetic observations from a different Cartesian solver, blind time and impulses."""
    from research.breakup import run
    from research.reconstruct import predict
    rng=np.random.default_rng(seed)
    parent=orbit(500)
    delay=137.
    log=np.log(1e-12)-(np.arange(100,1101,25)-500)/60
    at=integrate(parent[None],np.array([.02]),np.array([delay]),log,2.)[0,0]
    m,l,area,dv,_=release(seed,32,1000.,30000.)
    # Restrict the demonstration to identifiable, in-bounds cases.
    ix=np.flatnonzero((area>.003)&(area<.18)&(np.linalg.norm(dv,axis=1)<35))[:5]
    if len(ix)<3:raise ValueError('Too few in-domain fragments')
    y=np.tile(at,(len(ix),1))
    y[:,3:]+=dv[ix]
    times=np.r_[np.arange(600.,21601.,900.),86400.]
    truth=integrate(y,area[ix],times-delay,log,5.)
    if not np.isfinite(truth).all():raise ValueError('Early boundary exit')
    obs=truth[:-1,:,:3]+rng.normal(0,noise,truth[:-1,:,:3].shape)
    tracks=[dict(id=int(i),seconds=times[:-1].tolist(),position_m=obs[:,j].tolist()) for j,i in enumerate(ix)]
    res=run(dict(parent=parent.tolist(),window=[0.,300.],tracks=tracks),True)
    fits=[]
    for j,(i,r) in enumerate(zip(ix,res['shared'],strict=True)):
        end=predict(parent,res['release_seconds'],r['dv'],r['area'],[86400.])[0]
        fits.append(dict(id=int(i),mass_kg=m[i],area_true=area[i],area_fit=r['area'],
            dv_true=dv[i].tolist(),dv_fit=r['dv'],dv_error=np.linalg.norm(dv[i]-r['dv']),
            relative_area_error=abs(r['area']/area[i]-1),error_24h_m=np.linalg.norm(end-truth[-1,j,:3]),
            failed=r['failed'],bound=r['area_bound']))
    return dict(seed=seed,sigma_m=noise,truth_s=delay,recovered_s=res['release_seconds'],
                failed=res['failed_fits'],fallback=res['fallback'],fits=fits)
