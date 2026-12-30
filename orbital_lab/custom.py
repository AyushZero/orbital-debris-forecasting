"""Controlled initial conditions. All internal states are inertial SI."""
import numpy as np
from orbital_lab.fragmentation import integrate, profile, release, yield_law, R


def number(obj, key, lo, hi):
    x = obj.get(key)
    if type(x) not in (int, float) or not lo <= x <= hi:
        raise ValueError(f'{key} must be between {lo} and {hi}')
    return x


def vector(obj, key, limit):
    v = obj.get(key)
    if type(v) != list or len(v) != 3 or any(type(x) not in (float, int) or not -limit <= x <= limit for x in v):
        raise ValueError(f'Invalid {key} vector')
    return np.array(v, float)


def basis(state):
    r = state[:3] / np.linalg.norm(state[:3])
    n = np.cross(r, state[3:])
    if np.linalg.norm(n) < 1e-6:
        raise ValueError('RTN undefined for radial flight')
    n /= np.linalg.norm(n)
    return np.column_stack((r, np.cross(n, r), n))


def cone(axis, degrees, n, rng):
    if np.linalg.norm(axis) < 1e-10:
        raise ValueError('Specify a nonzero release axis')
    z = axis / np.linalg.norm(axis)
    x = np.cross(z, np.eye(3)[np.argmin(abs(z))])
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    u = rng.uniform(np.cos(np.deg2rad(degrees)), 1., (n, 1))
    phi = rng.uniform(0., 2*np.pi, (n, 1))
    return u*z + np.sqrt(1-u*u)*(np.cos(phi)*x + np.sin(phi)*y)


def custom_packet(c, parent, times, params):
    opts = params['custom']
    kind = params['kind']
    mass = c['mass']
    limit = c['count']
    axis = basis(parent) if opts.get('frame') == 'rtn' else np.eye(3)
    if opts.get('frame') not in ('rtn','inertial'):
        raise ValueError('Select inertial or RTN coordinates')
    rng = np.random.default_rng(c['seed'] + 1000000)
    law = dict(regime=kind, limit=limit)
    bodies = []
    info = dict(law=law, energy_limited=False, energy_budget_J=c['energy'], actual_iqr=None)
    if kind == 'directed':
        budget = number(opts,'mass_kg',.001,mass-.001)
        law = yield_law(mass, scale=params.get('explosion_scale',1.))
        if params.get('yield_mode','fixed') == 'fixed':
            law.update(unconstrained=law['expected'],expected=limit)
        m, length, area, _, sample = release(c['seed'],limit,budget,c['energy'],law=law)
        if not len(m):
            raise ValueError('Insufficient ejecta mass for resolved fragments')
        direction = axis @ vector(opts,'direction',1e6)
        angle = number(opts,'cone_deg',0,180)
        speed = 10**rng.normal(.2*np.log10(area)+1.85,.4)
        dv = cone(direction,angle,len(m),rng)*speed[:,None]
        info.update(law=dict(sample['law'],regime='directional explosion'),
                    axis_eci=(direction/np.linalg.norm(direction)).tolist(),cone_deg=angle)
        for i in range(len(m)):
            bodies.append(dict(id=f'F-{i+1:03}',mass=m[i],length=length[i],area=area[i],
                               radius_m=np.sqrt(m[i]*area[i]/np.pi)))
    else:
        m = np.array([number(opts,'mass_kg',.001,50000 if kind=='incoming' else mass-.001)],float)
        area = number(opts,'area_m2',1e-6,1e4)/m[0]
        if area > 10:
            raise ValueError('A/m above 10 m²/kg outside this approximation')
        v = axis @ vector(opts,'velocity',90000 if kind=='incoming' else 1000)
        dv = v[None,:]
        law.update(resolved=1)
        bodies.append(dict(id='Incoming' if kind=='incoming' else 'Component',mass=m[0],
                           area=area,radius_m=number(opts,'radius_m',.001,100)))
    n = len(m)
    if kind == 'incoming':
        p = axis @ vector(opts,'position',100000)
        initial = np.r_[p*1000,dv[0]]
        if opts['frame']=='rtn':
            initial += parent
        if not R+120000 <= np.linalg.norm(initial[:3]) <= 1e8 or np.linalg.norm(initial[3:]) > 90000:
            raise ValueError('Check altitude (≥120 km), frame and velocity (≤90 km/s)')
        if parent is not None and np.linalg.norm(initial[:3]-parent[:3]) <= bodies[0]['radius_m']+opts['target_radius_m']:
            raise ValueError('Start outside the selected body. Use Collision for forced contact.')
        start = initial[None,:]
        info.update(initial_si=initial.tolist(),fragment_kg=m[0],residual_kg=0.,
                    momentum_residual=0.,kinetic_J=None,rms_m_s=None)
    else:
        rem = mass-m.sum()
        recoil = -(m@dv)/rem
        energy = .5*(np.sum(m[:,None]*dv**2)+rem*(recoil@recoil))
        if kind=='detach' and (energy == 0 or energy>c['energy']):
            raise ValueError('Use nonzero separation and an energy cap covering separation plus recoil')
        if energy > c['energy']:
            factor = np.sqrt(c['energy']/energy)
            dv *= factor
            recoil *= factor
            info.update(energy_limited=True,scale=factor)
        info.update(fragment_kg=m.sum(),residual_kg=rem,momentum_residual=np.linalg.norm(m@dv+rem*recoil),
                    kinetic_J=min(energy,c['energy']),recoil_m_s=recoil.tolist(),
                    rms_m_s=np.sqrt(np.average((dv*dv).sum(1),weights=m)))
        for obj, kick in zip(bodies,dv):
            obj.update(kick=np.linalg.norm(kick),dv=kick.tolist())
        bodies.append(dict(id='Survivor',mass=rem,area=number(opts,'survivor_am',1e-6,1),
                           radius_m=opts['target_radius_m'],remnant=True))
        start = np.tile(parent,(n+1,1))
        start[:,3:] += np.vstack((dv,recoil))
    for obj in bodies:
        obj.update(group=0,ready=600.,density=c['density'])
    ratios = np.array([o['area'] for o in bodies])
    atmosphere = profile()+np.log(c['density'])
    if kind == 'incoming':
        # A steep entry can cross the entire LEO band between minute samples.
        # Retain the last partial interval down to the model boundary.
        end = times[-1]
        times = np.linspace(0.,end,min(1440,int(end/5))+1)
        y = integrate(start,ratios,times,atmosphere,1.)/1000
        invalid = np.flatnonzero(~np.isfinite(y[:,0]).all(1))
        if len(invalid):
            j = invalid[0]
            lo, hi = times[j-1],times[j]
            last = y[j-1,0]
            while hi-lo > 1e-5:
                mid = (lo+hi)/2
                trial = integrate(y[j-1]*1000,ratios,np.array([mid-times[j-1]]),atmosphere,1.)[0,0]/1000
                if np.isfinite(trial).all():
                    lo,last = mid,trial
                else:
                    hi = mid
            y,times = y[:j],times[:j]
            if lo>times[-1]:
                times=np.r_[times,lo]
                y=np.concatenate([y,last[None,None,:]])
            if len(times)<2:
                raise ValueError('Start higher above the 120 km boundary')
            info['boundary_s']=lo
        # Independent, one-axis perturbations. No target covariance or Pc.
        delta = [number(opts,k,0,limit) if k in opts else 0.
                 for k,limit in [('position_sigma_m',10000),('velocity_sigma_m_s',100)]]
        if any(delta):
            dirs=np.zeros((6,6))
            dirs[:3,:3]=axis.T*delta[0]
            dirs[3:,3:]=axis.T*delta[1]
            dirs=dirs[np.linalg.norm(dirs,axis=1)>0]
            trials=initial+np.vstack((dirs,-dirs))
            if np.any(np.linalg.norm(trials[:,:3],axis=1)<R+120000):
                raise ValueError('Initial perturbation below model boundary')
            perturbed=integrate(trials,np.full(len(trials),ratios[0]),times,atmosphere,1.)/1000
            distances=np.linalg.norm(perturbed[:,:,:3]-y[:,:,:3],axis=2)
            info['sensitivity']=dict(samples=len(trials),times_s=times.tolist(),
                max_offset_km=[float(x) if np.isfinite(x) else None for x in distances.max(1)])
    else:
        y = integrate(start,ratios,times,atmosphere,10.)/1000
    info['above_profile'] = bool(np.any(np.linalg.norm(y[:,:,:3],axis=2)>R/1000+1100))
    return y,bodies,info,times


def compare(c, parent, t, params, tracks, neighbors, ids):
    """Numerical continuation of the selected state vs independent history forecasts."""
    area = number(params['custom'],'area_mass',1e-6,1.)
    tracks['numerical'] = integrate(parent[None],np.array([area]),t,profile()+np.log(c['density']),10.)[:,0]/1000
    ref = tracks['numerical']
    from orbital_lab.live import sweep
    from orbital_lab.conjunction import refine
    paths = {}
    for name, path in tracks.items():
        valid = np.logical_and.accumulate(np.isfinite(path).all(1))
        d = np.linalg.norm(path[:,:3]-ref[:,:3],axis=1)
        paths[name] = dict(states=[v.tolist() if ok else None for v,ok in zip(path,valid)],
                           separation_km=[float(x) if ok and np.isfinite(x) else None for x,ok in zip(d,valid)])
        # Hold surrounding paths fixed to isolate the selected engine's effect.
        if neighbors is not None:
            passes={}
            _, candidates=sweep(path[:,None],neighbors,c['threshold'],t)
            for j,_,k in candidates:
                if not valid[k+1]:continue
                dt=t[k+1]-t[k]
                miss,u,v=refine(neighbors[k,j]-path[k],neighbors[k+1,j]-path[k+1],dt)
                if miss<=c['threshold'] and (j not in passes or miss<passes[j]['km']):
                    passes[j]=dict(id=ids[j],km=miss,t=t[k]+u*dt,speed=v)
            paths[name]['passes']=sorted(passes.values(),key=lambda r:r['km'])
    return paths
