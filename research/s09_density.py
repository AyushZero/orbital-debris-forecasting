"""Spatial density corrections on a provisional full-force orbit, SI units."""
import erfa
import numpy as np
import pymsis
from astropy import units as u
from astropy.coordinates import CartesianRepresentation,GCRS,ITRS
from astropy.time import Time
from numba import njit
from debris.environment import drivers,HEIGHTS
from debris.prepare import DAY
from debris.model import R,MU
from debris.fast_forecast import xyz
from research.compiled_orbit import rate

OMEGA = 7.292115e-5


def spin(t):
    c,s = np.cos(OMEGA*t),np.sin(OMEGA*t)
    z = np.zeros_like(c)
    return np.stack([c,-s,z,s,c,z,z,z,z+1],axis=-1).reshape(-1,3,3)


def rotations(origin,duration):
    """Remove the diurnal rotation before interpolating hourly frame matrices."""
    grid = np.arange(0.,duration+3601.,3600.)
    times = Time(origin+np.repeat(grid,3),format="unix",scale="utc")
    basis = CartesianRepresentation(np.tile(np.eye(3),(len(grid),1)).T*u.m)
    fixed = GCRS(basis,obstime=times).transform_to(ITRS(obstime=times))
    matrices = fixed.cartesian.xyz.to_value(u.m).T.reshape(-1,3,3).transpose(0,2,1)
    return spin(grid)@matrices


def location(knots,t,r):
    hour = (t//3600).astype(int)
    frac = (t/3600-hour)[:,None,None]
    matrix = knots[hour]+frac*(knots[hour+1]-knots[hour])
    ecef = (spin(-t)@matrix@r[:,:,None])[:,:,0]
    lon,lat,h = erfa.gc2gd(1,ecef)
    return np.rad2deg(lon),np.rad2deg(lat),h/1000


class Density:
    def __init__(self,origin,weather,env,duration):
        self.origin = origin
        self.profile = env[1]
        self.knots = rotations(origin,duration)
        self.flux,self.avg,self.ap = drivers(weather,origin,origin,"persistence")[:3]

    def logs(self,t,r,local=True):
        h = (np.linalg.norm(r,axis=1)-R)/1000
        lon,lat,geo = location(self.knots,t,r)
        day = ((t+self.origin%DAY)//DAY).astype(int)
        def lookup(alt):
            z = np.clip((alt-100)/50,0,len(HEIGHTS)-1)
            i = z.astype(int).clip(max=len(HEIGHTS)-2)
            return self.profile[day,i]*(1-z+i)+self.profile[day,i+1]*(z-i)
        base,ellipsoid = lookup(h),lookup(geo)
        if not local:
            return base,ellipsoid,None
        stamp = np.rint((self.origin+t)*1e6).astype("datetime64[us]")
        rho = pymsis.calculate(stamp,lon,lat,geo,f107s=np.full(len(t),self.flux),
                  f107as=np.full(len(t),self.avg),aps=np.full((len(t),7),self.ap),version=2.)[:,0]
        if not np.all(np.isfinite(rho)&(rho>0)):
            raise ArithmeticError("invalid spatial density")
        return base,ellipsoid,np.log(rho.astype(float))


def ellipse(y,n=1536):
    """Equal time quadrature starting at the supplied true longitude."""
    p,f,g,h,k,L = y
    e = np.hypot(f,g)
    a = p/(1-e*e)
    peri = np.arctan2(g,f)
    nu = L-peri
    E0 = np.arctan2(np.sqrt(1-e*e)*np.sin(nu),e+np.cos(nu))
    phase = np.arange(n)*2*np.pi/n
    M = phase+E0-e*np.sin(E0)
    E = M.copy()
    for _ in range(8):
        E -= (E-e*np.sin(E)-M)/(1-e*np.cos(E))
    states = np.tile(y,(n,1))
    states[:,5] = peri+np.arctan2(np.sqrt(1-e*e)*np.sin(E),np.cos(E)-e)
    r,v = zip(*(xyz(s) for s in states))
    return phase*np.sqrt(a**3/MU),np.array(r),np.array(v)


def work(r,v,rho,rotating=True):
    air = np.cross([0.,0.,OMEGA],r) if rotating else 0.
    rel = v-air
    return 1.1*rho*np.linalg.norm(rel,axis=1)*np.sum(rel*v,axis=1)


def quadrature(y,density):
    t,r,v = ellipse(y)
    logs = density.logs(t,r)
    base,geo,local = [work(r,v,np.exp(a)) for a in logs]
    static = work(r,v,np.exp(logs[2]),False)
    radius = np.linalg.norm(r,axis=1)
    result = dict(work_Jkg_at_002=.02*local.sum()*t[1],local_profile=local.mean()/base.mean(),
                  geo_profile=geo.mean()/base.mean(),local_geo=local.mean()/geo.mean(),
                  static_rotating=static.mean()/local.mean(),
                  near_perigee=local[radius<=radius.min()+50000].sum()/local.sum())
    for n in (8,32,128):
        result[f"worst_{n}"] = np.max(abs(local.reshape(n,-1).mean(0)/local.mean()-1))
    return result


@njit(cache=True)
def block(y,times,area,env,net,logratio):
    pos = np.empty((len(times),3))
    pos[0] = xyz(y)[0]
    feat = np.zeros(4)
    for i in range(len(times)-1):
        t = times[i]
        dt = times[i+1]-t
        mid = .5*(logratio[i]+logratio[i+1])
        a = rate(t,y,area,logratio[i],env,net,feat)
        b = rate(t+dt/2,y+dt*a/2,area,mid,env,net,feat)
        c = rate(t+dt/2,y+dt*b/2,area,mid,env,net,feat)
        d = rate(times[i+1],y+dt*c,area,logratio[i+1],env,net,feat)
        z = y+dt/6*(a+2*b+2*c+d)
        radius = z[0]/(1+z[1]*np.cos(z[5])+z[2]*np.sin(z[5]))
        if not np.isfinite(radius):
            return y,pos[:i+1],3
        if radius<=R+120000 or radius>R+2100000:
            return y,pos[:i+1],1 if radius<=R+120000 else 2
        y = z
        pos[i+1] = xyz(y)[0]
    return y,pos,0


def forecast(initial,end,area,args,density,mode,step=60.,chunk=10800.):
    if mode not in ("profile","geo","local") or args[1][0] or step<=0 or chunk<step:
        raise ValueError("requires physical model and valid sampling")
    y = initial.copy()
    start = 0.
    truncated = 0
    while start<end:
        right = min(start+chunk,end)
        times = np.r_[np.arange(start,right,step),right]
        ratio = np.zeros(len(times))
        z,pos,status = block(y,times,area,*args,ratio)
        if mode!="profile":
            n = len(pos)
            base,geo,local = density.logs(times[:n],pos,mode=="local")
            ratio[:n] = (geo if mode=="geo" else local)-base
            if n<len(times):
                truncated += 1
                ratio[n:] = ratio[n-1]
            z,pos,status = block(y,times,area,*args,ratio)
        y = z
        if status:
            right = times[len(pos)]
            break
        start = right
    return y,dict(status=("ok","lower","upper","divergent")[status],
                  days=right/DAY,held_blocks=truncated,last_km=(np.linalg.norm(pos[-1])-R)/1000)
