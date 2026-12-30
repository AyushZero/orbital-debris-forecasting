"""Odyssey engineering workflow. No research archives, trainable parameters or remote writes."""
from datetime import datetime, timezone
import re

import numpy as np
from sgp4.propagation import gstime

from orbital_lab import demos, live, catalog
from orbital_lab.custom import custom_packet, number, vector
from orbital_lab.engine import curve
from orbital_lab.descent import collect


def utc_stamp(text):
    if not isinstance(text,str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?Z',text):
        raise ValueError('Use a UTC epoch ending in Z')
    d=datetime.fromisoformat(text[:-1]+'+00:00')
    if not 1957<=d.year<=2100:
        raise ValueError('Epoch outside 1957–2100')
    return d.timestamp()


def stamp(t):
    return datetime.fromtimestamp(t,timezone.utc).isoformat().replace('+00:00','Z')


def snapshot(request,epoch,auto):
    if request.get('scope')=='file':
        return None
    if request.get('scope')!='live':
        raise ValueError('Choose a catalogue scope')
    key=request.get('snapshot')
    if key is not None and (type(key)!=str or not re.fullmatch('[0-9a-f]{64}',key)):
        raise ValueError('Invalid snapshot')
    key,_,_,warning=catalog.load(key)
    src=dict(mode='live',snapshot=key,epoch=epoch,auto=auto,
             mass=number(request,'neighbor_mass_kg',50,50000),radius=number(request,'neighbor_radius_m',.01,10))
    live.validate_source(src)
    return dict(src,exclude=set(),warning=warning)


def evaluate(req):
    from orbital_lab.scenario import simulate_scene, settings, finish, branch
    demos.keys(req,['mode','document','scope'],['snapshot','neighbor_mass_kg','neighbor_radius_m','orbit_only'])
    doc=req['document']
    if not isinstance(doc,dict):raise ValueError('Expected an input document')
    if type(req.get('orbit_only',False))!=bool or (req.get('orbit_only') and doc.get('format')!='odyssey/1'):
        raise ValueError('Satellites only requires an odyssey/1 population')
    epoch=utc_stamp(doc.get('epoch_utc'))
    bg=snapshot(req,epoch,doc.get('auto',True))
    if doc.get('format')=='odyssey/1':
        result=simulate_scene(demos.request(doc,req.get('orbit_only',False)),bg)
    else:
        if doc.get('format')!='odyssey/2' or doc.get('frame')!='TEME':
            raise ValueError('Use odyssey/2 with Earth-centred TEME coordinates')
        demos.keys(doc,['format','frame','title','kind','epoch_utc','mass_kg','radius_m'],
                   ['hours','seed','auto','energy_j','fragment_cap','screen_km','id','area_m2','position_km',
                    'velocity_km_s','position_sigma_m','velocity_sigma_m_s','satellites','release','samples'])
        if not isinstance(doc['title'],str) or not 1<=len(doc['title'])<=72:raise ValueError('Invalid title')
        opts=settings(dict(mode='fleet',count=doc.get('fragment_cap',48),hours=doc.get('hours',1),
            energy=doc.get('energy_j',200000),seed=doc.get('seed',7),threshold=doc.get('screen_km',2),
            auto=doc.get('auto',True)))
        kind=doc['kind']
        if not isinstance(kind,str) or kind not in ('incoming','update','add','directed','detach','breakup'):
            raise ValueError('Unknown operation')
        ident=doc.get('id')
        mass=number(doc,'mass_kg',.001,50000)
        radius=number(doc,'radius_m',.001,100)
        if kind in ('directed','detach','breakup'):
            if not bg or type(ident)!=str or not ident.isdigit():
                raise ValueError('For an observed release use an active catalogue ID and Live Earth')
            if set(doc)&{'satellites','position_km','velocity_km_s','samples','area_m2','position_sigma_m','velocity_sigma_m_s'}:
                raise ValueError('A catalogue release uses the parent state at the event epoch')
            src={k:v for k,v in bg.items() if k not in ('exclude','warning')}
            p=dict(mode='event',kind=kind,target=ident,at=0,source=src,impactor=1,angle=45,
                   mass=mass,energy=opts['energy'],density=1,seed=opts['seed'],hours=opts['hours'],
                   threshold=opts['threshold'],count=opts['count'],yield_mode='model')
            if kind!='breakup':
                r=doc.get('release')
                demos.keys(r,['frame','mass_kg','survivor_am']+(['direction','cone_deg'] if kind=='directed'
                           else ['velocity','radius_m','area_m2']))
                p['custom']=dict(r,target_radius_m=radius)
            elif 'release' in doc:raise ValueError('Use directed for a release axis')
            result=branch(p)
        else:
            if 'release' in doc:raise ValueError('Use a release operation')
            times=np.arange(0,opts['hours']*3600+1,60.)
            area=number(doc,'area_m2',.000001,10000)
            o=dict(frame='inertial',mass_kg=mass,radius_m=radius,area_m2=area,
                   position=vector(doc,'position_km',100000).tolist(),
                   velocity=(vector(doc,'velocity_km_s',90)*1000).tolist())
            for k in ('position_sigma_m','velocity_sigma_m_s'):
                if k in doc:o[k]=doc[k]
            if 'samples' in doc:
                if set(doc)&{'position_sigma_m','velocity_sigma_m_s'}:
                    raise ValueError('Perturbations require a propagated initial state')
                times,cloud=sampled(doc)
                bodies=[dict(id='Incoming',mass=mass,radius_m=radius,area=area/mass,ephemeris=True)]
                info=dict(law=dict(regime='supplied ephemeris',resolved=1),fragment_kg=mass)
            else:
                cloud,bodies,info,times=custom_packet(opts,None,times,dict(kind='incoming',custom=o))
            baseline=None
            if kind=='update':
                if not isinstance(ident,str):raise ValueError('Provide the original object ID')
                bodies[0]['id']=ident
            elif ident is not None:raise ValueError('Only updates replace existing IDs')
            else:bodies[0]['id']='Arrival' if kind=='incoming' else 'New-body'
            if 'satellites' in doc:
                preset=dict(title=doc['title'],epoch_utc=doc['epoch_utc'],satellites=doc['satellites'])
                rest,objects=demos.propagate(preset,times)
                keys=[b['id'] for b in objects]
                if kind=='update' and ident in keys:
                    i=keys.index(ident)
                    baseline=rest[:,i]
                    rest=np.delete(rest,i,axis=1)
                    objects.pop(i)
                if bodies[0]['id'] in [b['id'] for b in objects]:raise ValueError('Duplicate ID')
                cloud=np.concatenate([cloud,rest],axis=1)
                bodies+=objects
            if kind=='update' and baseline is None:
                if not bg:raise ValueError('Update ID missing from the file population')
                _,sats,_,idx=live.population(bg['snapshot'])
                if ident not in idx:raise ValueError('Update ID is not in the active catalogue')
                baseline=live.paths([sats[idx[ident]]],epoch+times)[:,0]
                bg['exclude'].add(ident)
            if not bg and len(bodies)==1 and kind!='update':
                raise ValueError('Select Live Earth or supply a satellite population')
            if any(np.linalg.norm(cloud[0,i,:3]-cloud[0,0,:3])*1000<=radius+b['radius_m']
                   for i,b in enumerate(bodies[1:],1)):
                raise ValueError('Objects overlap at the initial epoch')
            event=dict(source_mode='live' if bg else 'fleet',hypothetical=True,utc=stamp(epoch),
                       collision=None,auto=opts['auto'],operation=kind)
            cfg=dict(mode='event',kind='incoming',target=bodies[0]['id'],at=0,source={'mode':'fleet'},
                     count=opts['count'],seed=opts['seed'],threshold=opts['threshold'],density=1,custom=o)
            auto=dict(opts,limit=opts['count'],window_s=times[-1] if 'samples' in doc else opts['hours']*3600,
                      preset_epoch=epoch) if opts['auto'] else None
            result=finish(cfg,times,cloud,bodies,0.,gstime(2440587.5+epoch/86400),
                dict(event=event,release=info,packet=1,trends={'release':curve(cloud[:,:1],times)},
                     frame='TEME approx.'),auto,background=bg)
            if baseline is not None:
                # Clip the counterfactual at the exact same time as playback.
                from orbital_lab.conjunction import interpolate
                n=len(result['states'])
                old=baseline[:n].copy()
                if n>=2 and result['duration']<times[n-1]:
                    dt=times[n-1]-times[n-2]
                    old[-1]=interpolate(old[-2],old[-1],dt,(result['duration']-times[n-2])/dt)
                result['baseline']=[v.tolist() if np.isfinite(v).all() else None for v in old]
    replay=dict(req)
    if bg:replay['snapshot']=bg['snapshot']
    result['operation']=dict(request=replay,document=doc,scope=req['scope'],epoch=epoch,
                             snapshot=bg['snapshot'] if bg else None,warning=bg.get('warning') if bg else None)
    assess(result)
    return result


def sampled(doc):
    rows=doc['samples']
    if not isinstance(rows,list) or not 2<=len(rows)<=360:raise ValueError('Expected 2–360 ephemeris samples')
    if any(type(r)!=list or len(r)!=7 or any(type(x) not in (int,float) for x in r) for r in rows):
        raise ValueError('Ephemeris rows require elapsed seconds and six components')
    a=np.asarray(rows,float)
    t=a[:,0]
    if not np.isfinite(a).all() or t[0]!=0 or not 1<=t[1]<=120 or not np.allclose(np.diff(t),t[1],rtol=0,atol=1e-6):
        raise ValueError('Use a uniform 1–120 s ephemeris from zero')
    r=np.linalg.norm(a[:,1:4],axis=1)
    if r.min()<6499 or r.max()>100000 or np.linalg.norm(a[:,4:],axis=1).max()>90:
        raise ValueError('Ephemeris outside supported Earth-orbit domain')
    if not np.allclose(a[0,1:],doc['position_km']+doc['velocity_km_s'],rtol=0,atol=1e-8):
        raise ValueError('Ephemeris start mismatch')
    return t,a[:,None,1:].copy()



def assess(root):
    """Summarize actual segments only. Separate contacts from screening candidates."""
    seg=root
    epoch=root.get('operation',{}).get('epoch')
    if epoch is None and root.get('event',{}).get('utc'):
        epoch=datetime.fromisoformat(root['event']['utc']).timestamp()
    if epoch is None and 'preset' in root['config']:
        epoch=demos.epoch(root['config']['preset'])
    rows=[]; coverage=[]; entries=[]; halt=None; offset=0.; index=0
    while seg:
        objects=seg['objects']
        cat=seg.get('event',{}).get('catalogue') or seg.get('catalogue')
        profile=dict(segment=index,offset=offset,duration=seg['duration'],objects=len(objects))
        if cat:
            profile.update({k:cat[k] for k in ('eligible','unavailable','partial','within','shown','fetched','snapshot')})
            for h in cat['closest']:
                rows.append(dict(segment=index,t=h['t'],elapsed=offset+h['t'],source=objects[h['fragment']]['id'],
                    other=h['id'],name=h['name'],km=h['km'],speed=h['speed'],position=h['position'],catalogue=True))
        coverage.append(profile)
        for h in seg['hits']:
            a,b=objects[h['j']],objects[h['i']]
            if a.get('catalogue') or b.get('catalogue'):continue
            rows.append(dict(segment=index,t=h['t'],elapsed=offset+h['t'],source=a['id'],other=b['id'],
                             km=h['km'],speed=h['speed'],edge=h['edge'],catalogue=False))
        if epoch is not None:
            collect(seg,epoch+offset,index,entries)
        if seg.get('halt'):halt=seg['halt']
        offset+=seg['duration']
        index+=1
        seg=seg.get('next')
    rows.sort(key=lambda r:r['elapsed'])
    root['assessment']=dict(epoch=epoch,duration=offset,coverage=coverage,encounters=rows,
        affected=len({r['other'] for r in rows if r['catalogue']}),entries=entries,
        halt=halt,probability=None,contacts=len(root.get('contacts',[])))
    if root.get('baseline'):
        delta=[np.linalg.norm(np.array(s[0][:3])-b[:3]) if b and s[0] else None
               for s,b in zip(root['states'],root['baseline'])]
        root['assessment']['deviation_km']=delta


def ingest(req):
    from orbital_lab.formats import normalize
    demos.keys(req,['mode','text'])
    return normalize(req['text'])
