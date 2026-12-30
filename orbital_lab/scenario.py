"""Typed, bounded scenario inputs and common ephemeris export."""
from datetime import datetime,timezone
import json
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd
from sgp4.propagation import gstime
from orbital_lab.engine import MODELS,PARENTS,DAY,tracked,curve,PORTABLE,EXPORT
from orbital_lab.fragmentation import simulate,calibration,reconstruct_demo,fleet,impact,R,yield_law
from orbital_lab.contacts import first_contact,collide,crossing,staged_third,MAX_EVENTS
from orbital_lab.conjunction import screen,encounter,interpolate
from orbital_lab.custom import custom_packet, compare, number, basis, vector
from orbital_lab import demos

DEFAULT=dict(mode='tracked',parent='cosmos1408',count=64,seed=7,model='shared',day=0,
             hours=3,threshold=25.,mass=1000.,energy=30000.,altitude=450.,density=1.,
             calibration=None,edge=False,radius=.5,correlation=0.,scale=1.)
BOUNDS=dict(count=(8,96),seed=(0,999999),day=(0,180),hours=(1,24),threshold=(.01,150),
            mass=(50.,50000.),energy=(1.,1e7),altitude=(300.,900.),density=(.1,10.),
            radius=(.01,100.),correlation=(-.95,.95),scale=(.1,10.))

def settings(params):
    if type(params)!=dict or set(params)-set(DEFAULT)-{'geometry','auto','limit','preset'}:raise ValueError('Unknown settings')
    c={**DEFAULT,**params}
    if c.get('geometry','random') not in ('random','crossing','miss','cascade') or type(c.get('auto',True))!=bool:
        raise ValueError('Invalid contact settings')
    if type(c.get('limit',48))!=int or not 8<=c.get('limit',48)<=96:raise ValueError('Invalid sample cap')
    for k,(lo,hi) in BOUNDS.items():
        if k=='count' and 'preset' in c:
            if c['mode']!='fleet' or c.get('geometry','random')!='random':raise ValueError('Invalid preset mode')
            _,bodies=demos.initial(c['preset'])
            lo=hi=len(bodies)
        x=c[k]
        if type(x) not in (float,int) or not lo<=x<=hi:raise ValueError(f'{k} must be between {lo} and {hi}')
        if type(DEFAULT[k]) is int:
            if x!=int(x):raise ValueError(f'{k} must be an integer')
            c[k]=int(x)
    if c['mode'] not in ('fleet','tracked','synthetic','encounter') or c['parent'] not in PARENTS or c['model'] not in MODELS:
        raise ValueError('Unknown scenario')
    choices=[None,*PARENTS]
    if c['mode']=='synthetic':
        choices.extend('transfer:'+g for g in ('cosmos1408','both2009','fengyun'))
    if c['calibration'] not in choices or type(c['edge'])!=bool:raise ValueError('Invalid controls')
    return c

def satellites(c,t):
    if 'preset' in c:return demos.propagate(c['preset'],t)
    y,objects=fleet(c,t)
    if c.get('geometry','random')!='random':
        y[:,:2]=crossing(t,50. if c['geometry']=='miss' else 0.)
    for o in objects:
        o.update(mass=c['mass'],radius_m=c['radius'])
    if c.get('geometry')=='cascade':
        # The fixture must be invariant to the time at which a user branches.
        tt=np.arange(0,601,60.)
        pair=crossing(tt,0.)
        y[:,2]=staged_third(pair,tt,objects,c,t)
    return y,objects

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

def branch(params,background=None):
    """Reproduce the selected state from server-owned inputs and the playback clock."""
    fields={'mode','source','target','at','kind','impactor','angle','count','seed',
            'mass','energy','density','threshold','hours'}
    if set(params)-{'yield_mode','explosion_scale','partner','custom','screen_source'}!=fields or params['kind'] not in ('breakup','collision','incoming','detach','directed','engines'):
        raise ValueError('Invalid event settings')
    kind=params['kind']
    opts=params.get('custom')
    if opts is not None or kind not in ('breakup','collision'):
        if type(opts)!=dict or kind=='breakup':raise ValueError('Invalid custom scenario')
        if kind in ('detach','incoming','directed'):number(opts,'target_radius_m',.001,100.)
    scale=params.get('explosion_scale',1.)
    if type(scale) not in (int,float) or not .1<=scale<=1 or params.get('yield_mode','fixed') not in ('fixed','model'):
        raise ValueError('Invalid yield settings')
    live=isinstance(params['source'],dict) and params['source'].get('mode')=='live'
    src=params['source'] if live else settings(params['source'])
    if src['mode'] not in ('fleet','tracked','live'):raise ValueError('Select a satellite or tracked object')
    partner=params.get('partner')
    if partner is not None and (opts is not None or not live or params['kind']!='collision' or type(partner)!=str or not partner.isdigit()):
        raise ValueError('Invalid hypothetical partner')
    for key,lo,hi in [('at',0,1800 if live else 3600*src['hours']),('impactor',.01,5000),('angle',.1,180)]:
        if type(params[key]) not in (int,float) or not lo<=params[key]<=hi:
            raise ValueError(f'Invalid {key}')
    c=settings({k:params[k] for k in ('count','seed','mass','energy','density','threshold','hours')})
    at=params['at']
    t=np.arange(0,3600*c['hours']+1,60.)
    before=np.arange(0,60*(int(at//60)+2),60.)
    # Preserve the source's RK4 step boundaries for exact interpolation. Adding a
    # fractional event epoch inside the last step would change its endpoint.
    grid=np.unique(np.r_[before[:-1],at+t])
    tracked_source=src['mode']=='tracked'
    mixed_parent=False
    if 'screen_source' in params:
        from orbital_lab.live import validate_source
        screen_src=params['screen_source']
        validate_source(screen_src)
        if 'preset' not in src or screen_src['epoch']!=demos.epoch(src['preset']):
            raise ValueError('Catalogue and file epochs must agree')
        background=dict(screen_src,epoch=screen_src['epoch']+at,exclude=set())
        mixed_parent=isinstance(params['target'],str) and params['target'].isdigit()
        if mixed_parent:
            from orbital_lab.live import seed
            new_src=dict(screen_src,epoch=background['epoch'])
            states,chosen=seed(new_src,0,params['target'])
            parent=states[0]
            if kind=='incoming':
                background.update(masses={params['target']:c['mass']},radii={params['target']:opts['target_radius_m']})
            else:background['exclude'].add(params['target'])
    if live:
        from orbital_lab.live import seed,neighbors
        states,chosen=seed(src,at,params['target'],partner)
        epoch=src['epoch']
        rotation=gstime(2440587.5+(epoch+at)/DAY)-at*7.292115e-5
        # The launch state is a direct SGP4 evaluation, independent of display quantization.
        parent=states[0]
    elif tracked_source:
        p,origin,_,_=forecast(src['parent'],src['count'],src['seed'])
        epoch=origin+DAY*src['day']
        y=p.at(src['model'],epoch+grid)
        details=[dict(id=k) for k in p.ids]
        rotation=gstime(2440587.5+epoch/DAY)
        endpoints=p.at(src['model'],epoch+before[-2:])
    else:
        y,details=satellites(src,grid)
        rotation=gstime(2440587.5+demos.epoch(src['preset'])/DAY) if 'preset' in src else 0.
        endpoints=satellites(src,before)[0][-2:]
    if not live and not mixed_parent:
        y[np.maximum.accumulate(~np.isfinite(y).all(2),axis=0)]=np.nan
        ids=[o['id'] for o in details]
        if params['target'] not in ids:raise ValueError('Unknown target')
        i=ids.index(params['target'])
        last=np.round(endpoints,9)
        u=(at-before[-2])/60
        parent=last[0,i]
        if u and np.isfinite(last[1,i]).all():
            parent=interpolate(parent,last[1,i],60.,u)
        parent=parent*1000
        if not np.isfinite(y[np.searchsorted(grid,at),i]).all():raise ValueError('Target has exited')
    if not np.isfinite(parent).all() or np.linalg.norm(parent[:3])<R+120000:
        raise ValueError('Target outside model domain at event time')
    if kind=='engines':
        tracks={}
        if tracked_source:
            for model in MODELS:
                tracks[model]=p.at(model,epoch+at+t)[:,i]
        elif live or mixed_parent:
            from orbital_lab.live import paths,population
            if mixed_parent:epoch=screen_src['epoch']
            _,sats,_,lookup=population(screen_src['snapshot'] if mixed_parent else src['snapshot'])
            tracks['sgp4']=paths([sats[lookup[params['target']]]],epoch+at+t)[:,0]
        background=None if live else y[np.searchsorted(grid,at+t)] if mixed_parent else np.delete(y[np.searchsorted(grid,at+t)],i,axis=1)
        other=[] if live else [obj['id'] for j,obj in enumerate(details) if mixed_parent or j!=i]
        return dict(paths=compare(c,parent,t,params,tracks,background,other),step=60,request=params,
                    frame='Controlled ECI' if not (tracked_source or live or mixed_parent) else 'TEME approx.',
                    utc=epoch+at if live or tracked_source else demos.epoch(src['preset'])+at if 'preset' in src else None,artificial=tracked_source and PORTABLE,
                    rotation=rotation+at*7.292115e-5,units='km, km/s, elapsed seconds')
    center=parent.copy()
    collision=None
    if params['kind']=='collision':
        if opts is not None:
            if opts.get('frame') not in ('rtn','inertial'):raise ValueError('Invalid impact frame')
            v=vector(opts,'velocity',90000)
            if opts['frame']=='rtn':v=basis(parent)@v
            if not .01<=np.linalg.norm(v)<=90000:raise ValueError('Check relative speed')
            m,n=c['mass'],params['impactor']
            center[3:]+=n/(m+n)*v
            collision=dict(relative_m_s=np.linalg.norm(v),available_J=.5*m*n/(m+n)*(v@v),
                           projectile_m_s=(parent[3:]+v).tolist(),forced=True)
        elif partner:
            # Explicit counterfactual co-location. Retain both instantaneous velocities.
            m,n=c['mass'],params['impactor']
            center[3:]=(m*parent[3:]+n*states[1,3:])/(m+n)
            speed=np.linalg.norm(states[1,3:]-parent[3:])
            if speed<1e-6:raise ValueError('No relative impact velocity')
            collision=dict(relative_m_s=speed,available_J=.5*m*n/(m+n)*speed**2,
                           projectile_m_s=states[1,3:].tolist(),partner=chosen[1],
                           original_distance_km=np.linalg.norm(parent[:3]-states[1,:3])/1000)
        else:center,collision=impact(parent,c['mass'],params['impactor'],params['angle'])
        c['mass']+=params['impactor']
        c['energy']=min(c['energy'],collision['available_J'])
    law=yield_law(params['mass'],params['impactor'],collision['relative_m_s']) if collision else yield_law(c['mass'],scale=scale)
    if params.get('yield_mode','fixed')=='fixed':
        law=dict(law,expected_fixed=c['count'],unconstrained=law['expected'])
        law['expected']=c['count']
    if kind in ('incoming','detach','directed'):
        cloud,frags,info,t=custom_packet(c,parent,t,params)
        if kind=='incoming' and not live:
            grid=np.unique(np.r_[before[:-1],at+t])
            y=p.at(src['model'],epoch+grid) if tracked_source else satellites(src,grid)[0]
    else:
        cloud,frags,info=simulate(c,t,initial=center,law=law)
    for o in frags:o.update(group=0,ready=600.,density=c['density'])
    event=dict(parent_si=parent.tolist(),center_si=center.tolist(),collision=collision,
               artificial=bool(PORTABLE or not tracked_source),source_mode=src['mode'])
    if live:
        exclude={partner} if kind=='incoming' else {params['target'],partner}
        background=dict(src,epoch=epoch+at,exclude={x for x in exclude if x})
        rest,details=np.empty((len(t),0,6)),[]
        if kind=='incoming':
            background.update(masses={params['target']:c['mass']},radii={params['target']:opts['target_radius_m']})
        event.update(subject=chosen[0],hypothetical=True)
    else:
        rest=y[np.searchsorted(grid,at+t)]
        if mixed_parent:
            event.update(subject=chosen[0],hypothetical=True,source_mode='live')
        elif kind!='incoming':
            rest=np.delete(rest,i,axis=1)
            details.pop(i)
        elif not tracked_source:
            details[i].update(mass=c['mass'],radius_m=opts['target_radius_m'])
    if tracked_source or live:event['utc']=datetime.fromtimestamp(epoch+at,timezone.utc).isoformat()
    if 'preset' in src:event['utc']=datetime.fromtimestamp(demos.epoch(src['preset'])+at,timezone.utc).isoformat()
    auto=not tracked_source and src.get('auto',True)
    event['auto']=auto
    if kind=='incoming' and any(np.linalg.norm(cloud[0,0,:3]-s[:3])*1000<=frags[0]['radius_m']+o.get('radius_m',0)
                                 for o,s in zip(details,rest[0])):
        raise ValueError('Initial overlap. Start earlier or use a forced impact.')
    return finish(dict(params,source=src),t,np.concatenate([cloud,rest],axis=1),
                  frags+details,600.,rotation+at*7.292115e-5,
                  dict(event=event,release=info,packet=len(frags),trends={'release':curve(cloud[:,:info['law']['resolved']],t)},
                       frame='TEME approx.' if tracked_source or background else 'Controlled ECI'),
                  dict(c,limit=params['count'],energy=params['energy'],window_s=c['hours']*3600,
                       live_epoch=epoch+at if live else None,snapshot=src.get('snapshot')) if auto else None,
                  background=background)

def scenario(params):
    from orbital_lab.operations import evaluate, assess, ingest
    if isinstance(params,dict) and params.get('mode')=='import':
        return ingest(params)
    if isinstance(params,dict) and params.get('mode')=='operations':
        return evaluate(params)
    result=simulate_scene(params)
    if 'event' in result or 'preset' in result.get('config',{}) or result.get('contacts'):
        assess(result)
    return result

def simulate_scene(params,background=None):
    if isinstance(params,dict) and params.get('mode')=='demo':
        demos.keys(params,['mode','document'],['orbit_only'])
        params=demos.request(params['document'],params.get('orbit_only',False))
    if isinstance(params,dict) and params.get('mode')=='event':return branch(params,background)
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
    elif mode=='fleet':
        if 'preset' in c:epoch=demos.epoch(c['preset'])
        y,details=satellites(c,t)
        extra.update(frame='TEME approx.' if background else 'Controlled ECI',trends={'fleet':curve(y,t)})
    elif mode=='synthetic':
        y,details,info=simulate(c,t)
        skip=600.
        extra.update(release=info,frame='Controlled ECI',trends={'release':curve(y,t)})
    else:
        t,y,risk=encounter(c['edge'],c['correlation'],c['radius'],c['scale'],c['seed'])
        details=[dict(id='Primary'),dict(id='Secondary')]
        extra.update(risk=risk,frame='Controlled ECI',trends={'relative':curve(y,t)})
    return finish(c,t,y,details,skip,gstime(2440587.5+epoch/DAY) if epoch else 0.,extra,
                  c if mode=='fleet' and c.get('auto',True) else None,background=background)

def finish(c,t,y,details,skip,rotation,extra,auto=None,depth=0,elapsed=0.,background=None):
    # Once a displayed arc leaves the model domain it is never silently revived.
    bad=np.maximum.accumulate(~np.isfinite(y).all(2),axis=0)
    y=y.copy()
    y[bad]=np.nan
    step=float(t[1]-t[0])
    if background:
        from orbital_lab.live import neighbors
        packet=len(details)
        def scan(times,states):
            return neighbors(background,background['epoch']+elapsed,times,states[:,:packet],
                             background['exclude'],c['threshold'],details[:packet])
        rest,others,coverage=scan(t,y)
        y=np.concatenate([y,rest],axis=1)
        details=details+others
        if c.get('kind')=='incoming' and any(np.linalg.norm(y[0,0,:3]-s[:3])*1000<=details[0]['radius_m']+o['radius_m']
                                               for s,o in zip(rest[0],others)):
            raise ValueError('Initial catalogue overlap. Start earlier.')
        if auto:
            auto=dict(auto,rescreen=True,live_epoch=background['epoch']+elapsed,snapshot=background['snapshot'])
    if auto:
        hit=first_contact(y,t,details)
        if hit and hit[0]<t[-1]-1e-6:
            at,i,j,k,u=hit
            nxt=collide(hit,y,t,details,auto,depth+1) if depth<MAX_EVENTS else None
            if nxt:
                if 'release' in extra:
                    # End any unperturbed free-flight diagnostics at contact.
                    info=extra['release']
                    info.pop('boundary_s',None)
                    if 'sensitivity' in info:
                        for key in ('times_s','max_offset_km'):
                            info['sensitivity'][key]=info['sensitivity'][key][:k+1]
                nt,ny,no,release,meta=nxt
                n=release['law']['resolved']
                meta['elapsed']=elapsed+at
                if auto.get('live_epoch') is not None:
                    meta['utc']=datetime.fromtimestamp(auto['live_epoch']+at,timezone.utc).isoformat()
                preset=c.get('preset') or c.get('source',{}).get('preset')
                if preset:
                    auto=dict(auto,preset_epoch=demos.epoch(preset)+c.get('at',0))
                if 'preset_epoch' in auto:
                    meta['utc']=datetime.fromtimestamp(auto['preset_epoch']+elapsed+at,timezone.utc).isoformat()
                cfg=dict(mode='event',kind='collision',target=' + '.join(meta['parents']),
                         at=elapsed+at,source={'mode':'fleet'},threshold=c['threshold'],seed=auto['seed'],
                         count=n,density=auto['density'])
                following=background
                if background:
                    following=dict(background,exclude=background['exclude']|set(meta['parents']))
                extra['next']=finish(cfg,nt,ny,no,600.,rotation+at*7.292115e-5,
                    dict(event=meta,release=release,packet=n+int(any(o.get('remnant') and o.get('group')==depth+1 for o in no)),
                         trends={'release':curve(ny[:,:n],nt)},frame=extra['frame']),
                    dict(auto,live_epoch=auto['live_epoch']+at) if auto.get('live_epoch') else auto,depth+1,elapsed+at,following)
            else:extra['halt']='Unresolved contact or event budget reached'
            # Stop at first entry. Never show a post-contact forecast of the removed parents.
            end=np.array([interpolate(a,b,t[k+1]-t[k],u) for a,b in zip(y[k],y[k+1])])
            y=np.concatenate((y[:k+1],end[None]),axis=0) if u else y[:k+1]
            t=np.r_[t[:k+1],at] if u else t[:k+1]
            if background and len(t)==1:
                coverage.update(closest=[],within=0)
            elif background:
                # Remove passes after the first impact. Keep original playback IDs.
                coverage=scan(t,y)[2]
                coverage['shown']=len(others)
            extra['trends']={'release':curve(y[:,:extra['release']['law']['resolved']],t)} if 'event' in extra else {'fleet':curve(y,t)}
    if background:
        extra.get('event',extra)['catalogue']=coverage
    if len(t)>1 and t[-1]-t[-2]!=step:extra['last_step']=float(t[-1]-t[-2])
    for i,obj in enumerate(details):
        ix=np.flatnonzero(~np.isfinite(y[:,i,0]))
        obj['exit_s']=float(t[ix[0]]) if len(ix) else None
    hits=screen(y,t,c['threshold'],skip,extra.get('packet',0)) if len(t)>1 else []
    if depth==0 and auto:
        timeline=[]
        child=extra.get('next')
        while child:
            e=child['event']
            center=np.array(e['center_si'][:3])/1000
            timeline.append(dict(generation=e['generation'],parents=e['parents'],elapsed_s=e['elapsed'],
                                 utc=e.get('utc'),position_km=center.tolist(),
                                 altitude_km=np.linalg.norm(center)-R/1000,
                                 relative_m_s=e['collision']['relative_m_s'],
                                 regime=child['release']['law']['regime'],
                                 resolved=child['release']['law']['resolved']))
            child=child.get('next')
        extra['contacts']=timeline
    return dict(config=c,version='1.1',units='km, km/s, elapsed seconds',step=step,
        duration=float(t[-1]),objects=details,states=serialize_states(y),hits=hits,
        skip=skip,rotation=rotation,**extra)

@lru_cache(3)
def reconstruction(noise):
    if noise not in (0,10,50):raise ValueError('Use 0, 10 or 50 metre noise')
    return reconstruct_demo(7,float(noise))

def encode(x):
    return json.dumps(x,allow_nan=False,separators=(',',':'),default=lambda v:v.item()).encode()

def learned_extension(request):
    from orbital_lab.followup import followup
    from research.cloud_memory import event
    from research.r6_preflight import FOLDS
    if type(request)!=dict or set(request)!={'root','depth','id'} or type(request['depth'])!=int or not 0<=request['depth']<=MAX_EVENTS:
        raise ValueError('Invalid follow-up request')
    d=scenario(request['root'])
    for _ in range(request['depth']):
        if not d.get('next'):raise ValueError('No such generation')
        d=d['next']
    if not d.get('release'):raise ValueError('No release')
    c=d['config']
    source=c.get('source',{})
    folds=[event(source['parent'])] if source.get('mode')=='tracked' else list(FOLDS)
    for i,obj in enumerate(d['objects']):
        if obj['id']==request['id'] and 'kick' in obj and i<d.get('packet',c['count']):
            child=d.get('next')
            while child:
                if obj['id'] in child['event']['parents']:raise ValueError('Fragment consumed by a later contact')
                child=child.get('next')
            return followup(obj,d['states'][0][i],c['density'],folds)
    raise ValueError('Select a fragment from this release')
