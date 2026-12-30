"""Portable, data-only scenarios. No file paths, model names or external data sources."""
from datetime import datetime, timezone
import re

import numpy as np

from orbital_lab.custom import number, vector
from orbital_lab.fragmentation import R, MU, integrate, profile

FORMAT = 'odyssey/1'


def keys(obj, required, optional=()):
    if type(obj) is not dict:
        raise ValueError('Expected a JSON object')
    missing = set(required)-obj.keys()
    extra = obj.keys()-set(required)-set(optional)
    if missing:
        raise ValueError('Missing field: '+sorted(missing)[0])
    if extra:
        raise ValueError('Unknown field: '+sorted(extra)[0])


def epoch(preset):
    try:
        stamp = datetime.strptime(preset['epoch_utc'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc)
        if 1957 <= stamp.year <= 2100:
            return stamp.timestamp()
    except (ValueError, TypeError):
        pass
    raise ValueError('Expected epoch_utc like 2027-01-01T00:00:00Z (1957–2100)')


def initial(preset):
    keys(preset, ['title','epoch_utc','satellites'])
    epoch(preset)
    if type(preset['title']) is not str or not 1 <= len(preset['title'].strip()) <= 72:
        raise ValueError('Supply a title of 1 to 72 characters')
    rows = preset['satellites']
    if type(rows) is not list or not 1 <= len(rows) <= 8:
        raise ValueError('Supply one to eight satellites')
    states, bodies = [], []
    reserved = {'incoming','component','survivor','remnant'}
    for row in rows:
        keys(row, ['id','mass_kg','radius_m','area_m2'], ['circular','position_km','velocity_km_s'])
        ident = row['id']
        if (type(ident) is not str or not re.fullmatch('[A-Za-z][A-Za-z0-9_-]{0,23}',ident)
                or ident.lower() in reserved or re.match(r'(?i)^(F-|G[0-9]+-)',ident)):
            raise ValueError('Use unique satellite IDs like Aurora-1 (24 letters, digits, _ or - max)')
        reserved.add(ident.lower())
        mass = number(row,'mass_kg',50,50000)
        radius = number(row,'radius_m',.01,100)
        area = number(row,'area_m2',.0001,10000)/mass
        if area > 1:
            raise ValueError('Satellite A/m exceeds 1 m²/kg')
        if 'circular' in row:
            if 'position_km' in row or 'velocity_km_s' in row:
                raise ValueError('Give either a circular orbit or a Cartesian state')
            circ = row['circular']
            keys(circ,['altitude_km','inclination_deg','raan_deg','phase_deg'])
            r = R+1000*number(circ,'altitude_km',150,50000)
            inc = np.deg2rad(number(circ,'inclination_deg',0,180))
            node, phase = [np.deg2rad(number(circ,k,0,360)) for k in ('raan_deg','phase_deg')]
            a = np.array([np.cos(node),np.sin(node),0.])
            b = np.array([-np.sin(node)*np.cos(inc),np.cos(node)*np.cos(inc),np.sin(inc)])
            pos = r*(np.cos(phase)*a+np.sin(phase)*b)
            vel = np.sqrt(MU/r)*(-np.sin(phase)*a+np.cos(phase)*b)
        else:
            pos = vector(row,'position_km',60000)*1000
            vel = vector(row,'velocity_km_s',12)*1000
            if not R+150000 <= np.linalg.norm(pos) <= R+5e7 or not 0 < vel@vel < 2*MU/np.linalg.norm(pos):
                raise ValueError('Check satellite altitude (150–50000 km) and bound velocity in km/s')
        for state,body in zip(states,bodies):
            if np.linalg.norm(state[:3]-pos)<=radius+body['radius_m']:
                raise ValueError('Satellite bodies overlap at the initial epoch')
        states.append(np.r_[pos,vel])
        bodies.append(dict(id=ident,mass=mass,radius_m=radius,area=area))
    return np.array(states), bodies


def propagate(preset,times):
    states, bodies = initial(preset)
    return integrate(states,np.array([b['area'] for b in bodies]),times,profile(),10.)/1000,bodies


def request(doc, orbit_only=False):
    keys(doc,['format','title','epoch_utc','satellites'],['event','hours','screen_km','energy_j','fragment_cap','seed','auto'])
    if doc['format'] != FORMAT or type(orbit_only) is not bool:
        raise ValueError('Expected an odyssey/1 scenario')
    preset = {k:doc[k] for k in ('title','epoch_utc','satellites')}
    _, bodies = initial(preset)
    source = dict(mode='fleet',preset=preset,hours=doc.get('hours',1),auto=doc.get('auto',True),
                  threshold=doc.get('screen_km',2),seed=doc.get('seed',7),limit=doc.get('fragment_cap',48),
                  energy=doc.get('energy_j',200000),mass=bodies[0]['mass'],count=len(bodies))
    if 'event' not in doc or orbit_only:
        return source
    e = doc['event']
    keys(e,['kind','target','frame'],['mass_kg','radius_m','area_m2','velocity','position',
         'direction','cone_deg','survivor_am','position_sigma_m','velocity_sigma_m_s'])
    common = ['kind','target','frame','mass_kg']
    fields = {'incoming':['radius_m','area_m2','position','velocity'],
              'detach':['radius_m','area_m2','velocity','survivor_am'],
              'directed':['direction','cone_deg','survivor_am'],
              'collision':['velocity']}
    kind = e['kind']
    if type(kind) is not str or kind not in fields:
        raise ValueError('Choose incoming, detach, directed or collision')
    keys(e,common+fields[kind],['position_sigma_m','velocity_sigma_m_s'] if kind=='incoming' else [])
    target = next((o for o in bodies if o['id']==e['target']),None)
    if target is None:
        raise ValueError('Event target must match a satellite ID')
    opts = {k:v for k,v in e.items() if k not in ('kind','target')}
    opts['target_radius_m'] = target['radius_m']
    return dict(mode='event',source=source,target=target['id'],kind=kind,at=0,custom=opts,
                mass=target['mass'],impactor=e['mass_kg'] if kind=='collision' else 1,angle=45,
                density=1.,count=source['limit'],yield_mode='model',
                **{k:source[k] for k in ('hours','threshold','seed','energy')})
