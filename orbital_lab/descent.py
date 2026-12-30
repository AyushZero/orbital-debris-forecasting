"""Engineering sensitivity only. Continue a numerical arc assuming an intact body."""
from functools import lru_cache

import numpy as np
import pymsis
from scipy.integrate import solve_ivp
from sgp4.propagation import gstime

from orbital_lab.fragmentation import R, rhs, profile

OMEGA = 7.292115e-5
MAX_CASES = 4


@lru_cache(None)
def lower_profile():
    # Match the simulator's 15 Dec 2021 MSIS 2.0 reference, including its
    # latitude/longitude averaging and archived prior-day/trailing inputs.
    h, lat, lon = np.indices((121,4,4)).reshape(3,-1)
    dates = np.full(len(h),np.datetime64('2021-12-15T00:00:00'))
    rho = pymsis.calculate(dates,lon*90.,lat*45.-67.5,h.astype(float),
        f107s=np.full(len(h),88.9),f107as=np.full(len(h),87.3962963),
        aps=np.full((len(h),7),4.25),version=2.0)[:,0]
    values = np.log(rho.reshape(121,16).mean(1).astype(float))
    if not np.isfinite(values).all() or (np.diff(values)>=0).any():
        raise ValueError('Invalid lower atmosphere')
    return values


def altitude(y):
    return (np.linalg.norm(y[:3])-R)/1000


def coordinates(state,utc):
    x,y,z=state[:3]
    lat=np.degrees(np.arctan2(z,np.hypot(x,y)))
    lon=np.degrees(np.arctan2(y,x)-gstime(2440587.5+utc/86400))
    return [float(lat),float((lon+180)%360-180)]


def crossing(state,area,seconds):
    """Confirm a descending boundary crossing instead of classifying every exit."""
    if altitude(state)<119.999 or altitude(state)>120.001+seconds*100:
        return None
    if altitude(state)<=120.001 and state[:3]@state[3:]<0:
        return 0.,state
    def boundary(t,y):
        return altitude(y)-120
    boundary.direction=-1
    boundary.terminal=True
    atm=profile()
    sol=solve_ivp(lambda t,y:rhs(y,area,atm),(0.,seconds+.05),state,events=boundary,
                  rtol=1e-9,atol=1e-6,max_step=1.)
    if sol.t_events[0].size:
        return float(sol.t_events[0][0]),sol.y_events[0][0]


def continue_intact(state,utc,area,scale,rtol=2e-7,method='LSODA'):
    logs=lower_profile()
    grid=np.arange(len(logs))
    def flight(t,y):
        # Constant two-point table lets the existing J2/rotating drag RHS
        # evaluate exactly the interpolated local density.
        value=np.interp(altitude(y),grid,logs)
        return rhs(y,area*scale,np.array([value,value]))
    def surface(t,y):
        return altitude(y)
    def skip(t,y):
        return altitude(y)-120.01
    surface.direction=-1
    skip.direction=1
    surface.terminal=skip.terminal=True
    sol=solve_ivp(flight,(0,3600),state,events=(surface,skip),method=method,
                  rtol=rtol,atol=1e-6,max_step=5.,dense_output=True)
    end=sol.t[-1]
    status='surface' if sol.t_events[0].size else 'skip' if sol.t_events[1].size else 'timeout' if sol.success else 'failed'
    record=dict(factor=scale,status=status,seconds=float(end))
    if status=='surface':
        record['point']=coordinates(sol.y[:,-1],utc+end)
    if scale==1:
        record['track']=[coordinates(sol.sol(s),utc+s) for s in np.linspace(0,end,64)]
    return record


def collect(segment,utc,index,out):
    info=segment.get('release',{})
    dt=segment['step']
    for i,obj in enumerate(segment['objects']):
        if obj.get('catalogue') or obj.get('ephemeris') or not obj.get('area'):
            continue
        boundary=i==0 and 'boundary_s' in info
        stop=info.get('boundary_s') if boundary else obj.get('exit_s')
        if stop is None or stop>segment['duration']+.001:
            continue
        if len(out)>=128:
            return
        j=len(segment['states'])-1 if boundary else int(np.ceil(stop/dt-1e-8))-1
        if j<0 or not segment['states'][j][i]:
            continue
        state=np.array(segment['states'][j][i])*1000
        area=obj['area']*obj.get('density',1.)
        impact=crossing(state,area,0. if boundary else stop-j*dt)
        if impact is None:
            continue
        delta,state=impact
        t=stop if boundary else j*dt+delta
        rec=dict(segment=index,id=obj['id'],t=t,utc=utc+t,point=coordinates(state,utc+t),
                 area_mass=obj['area'],cases=[])
        out.append(rec)
        if len(out)<=MAX_CASES:
            rec['cases']=[continue_intact(state,utc+t,area,f) for f in (.75,1.,1.25)]
