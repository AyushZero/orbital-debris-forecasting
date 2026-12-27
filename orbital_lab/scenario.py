"""Typed, bounded scenario inputs and common ephemeris export."""
from datetime import datetime,timezone
import json
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from sgp4.propagation import gstime
from orbital_lab.engine import MODELS,PARENTS,DAY,tracked,curve,PORTABLE,EXPORT
from orbital_lab.fragmentation import simulate,calibration,reconstruct_demo
from orbital_lab.conjunction import screen,encounter

DEFAULT=dict(mode='tracked',parent='cosmos1408',count=64,seed=7,model='shared',day=0,
             hours=3,threshold=25.,mass=1000.,energy=30000.,altitude=450.,density=1.,
             calibration=None,edge=False,radius=.5,correlation=0.,scale=1.)
BOUNDS=dict(count=(8,96),seed=(0,999999),day=(0,180),hours=(1,24),threshold=(.01,150),
            mass=(50.,50000.),energy=(1.,1e7),altitude=(300.,900.),density=(.1,10.),
            radius=(.01,100.),correlation=(-.95,.95),scale=(.1,10.))

def settings(params):
    if type(params)!=dict or set(params)-set(DEFAULT):raise ValueError('Unknown settings')
    c={**DEFAULT,**params}
    for k,(lo,hi) in BOUNDS.items():
        x=c[k]
        if type(x) not in (float,int) or not lo<=x<=hi:raise ValueError(f'{k} must be between {lo} and {hi}')
        if type(DEFAULT[k]) is int:
            if x!=int(x):raise ValueError(f'{k} must be an integer')
            c[k]=int(x)
    if c['mode'] not in ('tracked','synthetic','encounter') or c['parent'] not in PARENTS or c['model'] not in MODELS:
        raise ValueError('Unknown scenario')
    if c['calibration'] not in [None,*PARENTS] or type(c['edge'])!=bool:raise ValueError('Invalid controls')
    return c

@lru_cache(None)
def benchmark(parent):
    if PORTABLE:
        df=pd.read_csv(EXPORT/'errors.csv')
        g=df[(df.panel=='sync')&(df.cloud==parent)]
        return [dict(h=int(h),n=len(t),**{m:t[m].median() for m in MODELS}) for h,t in g.groupby('h')]
    # Complete archived synchronized cohort at each reference epoch, independent of display subset.
    a=pd.read_csv('results/attribution-v1/paired.csv')
    b=pd.read_csv('results/r3-v1/objects.csv')
    keys=['panel','h','id','cloud']
    g=a.merge(b[keys+['least_squares']],on=keys,validate='1:1')
    g=g[(g.panel=='sync')&(g.cloud==parent)]
    return [dict(h=int(h),n=len(t),**{m:t[m].median() for m in MODELS}) for h,t in g.groupby('h')]

@lru_cache(10)
def forecast(parent,n,seed):
    p,origin,total=tracked(parent,n,seed)
    days=np.arange(0,181,3)
    trends={m:curve(p.at(m,origin+days*DAY),days*DAY) for m in MODELS}
    return p,origin,total,trends

def serialize_states(y):
    a=np.round(y,9)
    return [[s if np.isfinite(s[0]) else None for s in row] for row in a.tolist()]

def scenario(params):
    c=settings(params)
    mode=c['mode']
    t=np.arange(0,3600*c['hours']+1,60.,dtype=float)
    extra={}
    skip=0
    epoch=None
    if mode=='tracked':
        if PORTABLE:extra['artificial']=True
        p,origin,total,trends=forecast(c['parent'],c['count'],c['seed'])
        epoch=origin+DAY*c['day']
        y=p.at(c['model'],epoch+t)
        details=[dict(id=k,age_s=origin-p.origin[i]) for i,k in enumerate(p.ids)]
        extra.update(cohort=total,benchmark=benchmark(c['parent']),trends=trends,frame='TEME',
                     epoch=datetime.fromtimestamp(epoch,timezone.utc).isoformat())
    elif mode=='synthetic':
        y,details,info=simulate(c,t)
        skip=600.
        extra.update(release=info,frame='Controlled ECI',trends={'release':curve(y,t)})
    else:
        t,y,risk=encounter(c['edge'],c['correlation'],c['radius'],c['scale'],c['seed'])
        details=[dict(id='Primary'),dict(id='Secondary')]
        extra.update(risk=risk,frame='Controlled ECI',trends={'relative':curve(y,t)})
    # Once a displayed arc leaves the model domain it is never silently revived.
    bad=np.maximum.accumulate(~np.isfinite(y).all(2),axis=0)
    y=y.copy()
    y[bad]=np.nan
    for i,obj in enumerate(details):
        ix=np.flatnonzero(bad[:,i])
        obj['exit_s']=float(t[ix[0]]) if len(ix) else None
    hits=screen(y,t,c['threshold'],skip)
    return dict(config=c,version='1.0',units='km, km/s, elapsed seconds',step=float(t[1]-t[0]),
        duration=float(t[-1]),objects=details,states=serialize_states(y),hits=hits,
        skip=skip,rotation=gstime(2440587.5+epoch/DAY) if epoch else 0.,**extra)

@lru_cache(3)
def reconstruction(noise):
    if noise not in (0,10,50):raise ValueError('Use 0, 10 or 50 metre noise')
    return reconstruct_demo(7,float(noise))

def encode(x):
    return json.dumps(x,allow_nan=False,separators=(',',':'),default=lambda v:v.item()).encode()
