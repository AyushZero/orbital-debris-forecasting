"""Deterministic swept sphere contacts for controlled scenarios only."""
import numpy as np
from numba import njit
from scipy.optimize import brentq
from orbital_lab.conjunction import interpolate
from orbital_lab.fragmentation import integrate,profile,rhs,orbit,simulate,yield_law

MAX_EVENTS=4
MAX_ACTIVE=256

@njit(cache=True)
def candidates(y,t,radius,groups,ready):
    # Conservative bounding box of the Hermite segment's Bezier control hull.
    for k in range(len(t)-1):
        dt=t[k+1]-t[k]
        for i in range(len(radius)):
            if radius[i]<=0 or not np.isfinite(y[k+1,i,0]):continue
            for j in range(i):
                if radius[j]<=0 or not np.isfinite(y[k+1,j,0]):continue
                if groups[i]==groups[j] and t[k+1]<=ready[i]:continue
                bound=radius[i]+radius[j]
                for axis in range(3):
                    a=y[k,i,axis]-y[k,j,axis]
                    b=y[k+1,i,axis]-y[k+1,j,axis]
                    c=a+dt/3*(y[k,i,axis+3]-y[k,j,axis+3])
                    d=b-dt/3*(y[k+1,i,axis+3]-y[k+1,j,axis+3])
                    if min(a,b,c,d)>bound or max(a,b,c,d)<-bound:break
                else:yield k,i,j

def entry(a,b,dt,radius,start=0.):
    # Bracket entry between stationary distances, including grazing contacts.
    r=a[:3];v=a[3:]*dt;d=b[:3]-r
    c=3*d-2*v-dt*b[3:];e=v+dt*b[3:]-2*d
    roots=np.roots([3*e@e,5*e@c,4*v@e+2*c@c,3*(r@e+v@c),v@v+2*r@c,r@v])
    def gap(u):return np.linalg.norm(r+u*(v+u*(c+u*e)))-radius
    lo=start
    if gap(lo)<=0:return lo
    for hi in sorted([z.real for z in roots if abs(z.imag)<1e-7 and start<z.real<1]+[1.]):
        if gap(hi)<=0:return brentq(gap,lo,hi,xtol=1e-14)
        if gap(hi)<1e-11:return hi
        lo=hi

def first_contact(y,t,objects):
    radius=np.array([o.get('radius_m',0.) for o in objects])/1000
    group=np.array([o.get('group',-i-1) for i,o in enumerate(objects)])
    ready=np.array([o.get('ready',0.) for o in objects])
    best=None
    for k,i,j in candidates(y,t,radius,group,ready):
        if objects[i].get('catalogue') and objects[j].get('catalogue'):continue
        # Docked objects may share a GP solution. An overlap already present at
        # the start of a segment is not evidence of a new crossing.
        if (objects[i].get('catalogue') or objects[j].get('catalogue')) and np.linalg.norm(
                y[k,i,:3]-y[k,j,:3])<=radius[i]+radius[j]:continue
        if best and best[0]<t[k]:break
        dt=t[k+1]-t[k]
        start=max(0.,(ready[i]-t[k])/dt) if group[i]==group[j] else 0.
        u=entry(y[k,i]-y[k,j],y[k+1,i]-y[k+1,j],dt,radius[i]+radius[j],start)
        if u is not None:
            hit=(float(t[k]+u*dt),int(i),int(j),int(k),float(u))
            if best is None or hit<best:best=hit
    return best

def backward(y,seconds,area=.01):
    """Construct a deliberate test crossing by integrating backwards from a specified point."""
    rho=profile()
    while seconds>0:
        h=-min(seconds,2.)
        a=rhs(y,area,rho);b=rhs(y+h*a/2,area,rho)
        c=rhs(y+h*b/2,area,rho);d=rhs(y+h*c,area,rho)
        y=y+h*(a+2*b+2*c+d)/6
        seconds+=h
    return y

def crossing(times,miss):
    p=orbit(600)
    q=p.copy()
    speed=np.linalg.norm(q[3:])
    q[4:]=speed*np.array([np.cos(np.deg2rad(63)),np.sin(np.deg2rad(63))])
    q[0]+=miss
    return integrate(np.array([backward(x,120.) for x in (p,q)]),
                     np.full(2,.01),times,profile(),2.)/1000

def staged_third(pair,t,objects,config,out_times):
    """Aim a test satellite at a sampled child. No hardcoded collision decision."""
    hit=first_contact(pair,t,objects[:2])
    if not hit:raise ValueError('Fixture could not establish initial contact')
    nt,ny,no,_,_=collide(hit,pair,t,objects[:2],config,1)
    # Deliberate crossing at +300 s. Rewind under the same force assumptions.
    candidates=[i for i,o in enumerate(no) if 'kick' in o and np.isfinite(ny[5,i]).all()]
    if not candidates:raise ValueError('No surviving test fragment')
    i=max(candidates,key=lambda j:no[j]['mass'])
    point=ny[5,i]*1000
    n=np.cross(point[:3],point[3:])
    point[3:]=np.linalg.norm(point[3:])*n/np.linalg.norm(n)
    return integrate(backward(point,hit[0]+nt[5])[None],np.array([.01]),out_times,profile(),2.)[:,0]/1000

def collide(hit,y,t,objects,config,generation):
    at,i,j,k,u=hit
    if objects[i]['mass']<objects[j]['mass']:i,j=j,i
    p,q=[1000*interpolate(y[k,n],y[k+1,n],t[k+1]-t[k],u) for n in (i,j)]
    m,n=objects[i]['mass'],objects[j]['mass']
    center=(m*p+n*q)/(m+n)
    speed=np.linalg.norm(p[3:]-q[3:])
    energy=.5*(m/(m+n))*n*speed**2
    law=yield_law(m,n,speed)
    law['target_area']=objects[i]['area']
    refresh=config.get('rescreen',False)
    other=[s for s in range(len(objects)) if s not in (i,j) and np.isfinite(y[k+1,s,0])
           and not (refresh and objects[s].get('catalogue'))]
    cap=min(config.get('limit',48),MAX_ACTIVE-len(other)-1-(48 if refresh else 0))
    if cap<1 or energy<=0:return None
    # Child states are sampled from the exact contact time. The final partial
    # minute is clipped in playback and screening by the caller.
    duration=(config.get('window_s',t[-1]) if generation==1 else t[-1])-at
    sampled=any(objects[s].get('ephemeris') for s in other)
    nt=np.arange(0,duration,min(60.,t[1]-t[0]) if sampled else 60.)
    nt=np.r_[nt,duration]
    c=dict(seed=(config['seed']+generation*109)%1000000,count=cap,mass=m+n,
           energy=min(config['energy'],energy),calibration=None,density=config['density'])
    cloud,children,release=simulate(c,nt,initial=center,law=law)
    for o in children:
        o.update(id=f"G{generation}-{o['id']}",group=generation,ready=600.,density=c['density'])
    # Surviving numerical orbits continue with their own area and density.
    survivors=[dict(objects[s],ready=max(0,objects[s].get('ready',0.)-at)) for s in other]
    if other:
        initial=np.array([1000*interpolate(y[k,s],y[k+1,s],t[k+1]-t[k],u) for s in other])
        area=np.array([o['area']*o.get('density',1.) for o in survivors])
        rest=integrate(initial,area,nt,profile(),10.)/1000
        # A different pair can collide while an uploaded OEM arc survives.
        # Keep the supplied trajectory instead of fitting a new numerical orbit.
        for a,s in enumerate(other):
            if not objects[s].get('ephemeris'):continue
            for l,time in enumerate(at+nt):
                if time>t[-1]+1e-6:
                    rest[l,a]=np.nan
                    continue
                b=min(len(t)-2,max(0,np.searchsorted(t,time)-1))
                dt=t[b+1]-t[b]
                rest[l,a]=interpolate(y[b,s],y[b+1,s],dt,min(1.,(time-t[b])/dt))
        if config.get('live_epoch') and not refresh:
            from orbital_lab.live import population,paths
            _,sats,_,lookup=population(config['snapshot'])
            indices=[a for a,obj in enumerate(survivors) if obj.get('catalogue')]
            if indices:
                rest[:,indices]=paths([sats[lookup[survivors[a]['id']]] for a in indices],
                                      config['live_epoch']+at+nt)
        cloud=np.concatenate([cloud,rest],axis=1)
    meta=dict(parents=[objects[i]['id'],objects[j]['id']],parent_si=p.tolist(),
              projectile_si=q.tolist(),center_si=center.tolist(),generation=generation,
              contact_m=np.linalg.norm(p[:3]-q[:3]),combined_radius_m=objects[i]['radius_m']+objects[j]['radius_m'],
              collision=dict(relative_m_s=speed,available_J=energy),source_mode='fleet',artificial=True)
    if config.get('live_epoch'):meta.update(hypothetical=True,source_mode='live')
    return nt,cloud,children+survivors,release,meta
