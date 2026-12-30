"""SGP4 display and frozen hypothetical branches, separate from research data."""
from functools import lru_cache
import csv,io,json,re,struct,time
from urllib.request import urlopen
import numpy as np
from numba import njit
from sgp4 import omm
from sgp4.api import Satrec,SatrecArray,WGS72
from sgp4.propagation import gstime
from orbital_lab import catalog
from orbital_lab.conjunction import refine

DAY=86400.
WINDOW=1800
DISPLAY=48

def indian_ids(rows):
    path=catalog.CACHE/'india.json'
    if not path.exists() or time.time()-path.stat().st_mtime>7*DAY:
        stamp=catalog.CACHE/'owner-attempt'
        if not stamp.exists() or time.time()-stamp.stat().st_mtime>catalog.TTL:
            stamp.touch()
            try:
                allowed={str(o['NORAD_CAT_ID']) for o in rows}
                with urlopen('https://celestrak.org/pub/satcat.csv',timeout=25) as src:
                    data=csv.DictReader(io.TextIOWrapper(src,encoding='utf-8-sig'))
                    found=[r['NORAD_CAT_ID'] for r in data if r.get('OWNER')=='IND' and r.get('NORAD_CAT_ID') in allowed]
                if found:path.write_text(json.dumps(found))
            except (OSError,ValueError,csv.Error):pass
    return set(json.loads(path.read_text())) if path.exists() else set()

@lru_cache(3)
def population(key):
    _,stamp,rows,_=catalog.load(key)
    india=indian_ids(rows)
    sats=[];objects=[];lookup={}
    for row in rows:
        try:
            sat=Satrec()
            omm.initialize(sat,row,WGS72)
            if not np.isfinite([sat.no_kozai,sat.ecco,sat.bstar,sat.inclo]).all() or sat.no_kozai<=0:continue
        except (TypeError,KeyError,ValueError,OverflowError):continue
        ident=str(sat.satnum)
        if ident in lookup:continue
        name=re.sub(r'[^A-Za-z0-9 /()._+:-]','',str(row['OBJECT_NAME']))[:60]
        lookup[ident]=len(sats)
        sats.append(sat)
        objects.append(dict(id=ident,name=name,india=ident in india,
                            epoch=(sat.jdsatepoch-2440587.5+sat.jdsatepochF)*DAY))
    if not sats:raise ValueError('No supported active records')
    return stamp,sats,objects,lookup

def paths(sats,utc):
    days,s=np.divmod(np.asarray(utc,dtype=float),DAY)
    err,p,v=SatrecArray(sats).sgp4(days+2440587.5,s/DAY)
    y=np.concatenate([p,v],axis=2)
    y[err!=0]=np.nan
    return y.transpose(1,0,2)

def validate_source(source):
    if not isinstance(source,dict) or set(source)!={'mode','snapshot','epoch','mass','radius','auto'} or source.get('mode')!='live':
        raise ValueError('Invalid Live Earth source')
    for k,lo,hi in [('mass',50,50000),('radius',.01,10),('epoch',0,4102444800)]:
        if type(source[k]) not in (int,float) or not lo<=source[k]<=hi:raise ValueError('Invalid live assumption')
    if type(source['auto'])!=bool or not isinstance(source['snapshot'],str):raise ValueError('Invalid live options')
    stamp,*_=population(source['snapshot'])
    if abs(source['epoch']-stamp)>8*DAY:raise ValueError('Choose an epoch within eight days of this snapshot')

def trace(sat,epoch):
    period=2*np.pi*60/sat.no_kozai
    y=paths([sat],epoch+np.linspace(-period/2,period/2,145))[:,0,:3]
    return y.round(3).tolist() if np.isfinite(y).all() else []

def orbit(req):
    validate_source(req['source'])
    _,sats,_,idx=population(req['source']['snapshot'])
    if not isinstance(req.get('id'),str) or req['id'] not in idx:raise ValueError('Unknown satellite')
    return trace(sats[idx[req['id']]],req['source']['epoch'])

def live_window(req):
    if not isinstance(req,dict) or set(req)-{'epoch'}:raise ValueError('Invalid window')
    key,stamp,_,warning=catalog.load()
    _,sats,objects,lookup=population(key)
    now=time.time()
    epoch=req.get('epoch',int(now//60)*60)
    if type(epoch) not in (int,float) or abs(epoch-now)>DAY*2 or not np.isfinite(epoch):
        raise ValueError('Use Now to reset the live clock')
    if abs(stamp-now)>6*DAY:raise ValueError('Snapshot exceeds six days. Refresh before using Live Earth.')
    arr=paths(sats,epoch+np.arange(0,WINDOW+1,60))
    valid=np.isfinite(arr[0]).all(1)
    ids=np.flatnonzero(valid)
    if not len(ids):raise ValueError('No valid active states at this epoch')
    source=dict(mode='live',snapshot=key,epoch=epoch,auto=False,mass=1000,radius=.5)
    # Separate inclinations and nodes for visible context rather than a single constellation.
    sample=[int(ids[0])]
    bins=set()
    for i in ids:
        sat=sats[i]
        if sat.no_kozai<.055:continue
        bucket=int(sat.nodeo*3)
        if bucket in bins:continue
        bins.add(bucket);sample.append(int(i))
        if len(sample)>=17:break
    meta=dict(config=source,objects=[objects[i] for i in ids],serverUTC=time.time(),fetched=stamp,
              warning=warning,step=60,duration=WINDOW,rotation=gstime(2440587.5+epoch/DAY),
              frame='TEME',live=True,hits=[],traces={objects[i]['id']:trace(sats[i],epoch) for i in sample})
    header=json.dumps(meta,allow_nan=False,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    return struct.pack('<I',len(header))+header+arr[:,valid,:].astype('<f4').tobytes(order='C')

def seed(source,at,target,partner=None):
    validate_source(source)
    if not 0<=at<=WINDOW:raise ValueError('Time outside display window')
    _,sats,objects,idx=population(source['snapshot'])
    if not isinstance(target,str):raise ValueError('Invalid target')
    names=[target]+([partner] if partner else [])
    if len(set(names))!=len(names) or any(i not in idx for i in names):raise ValueError('Select distinct active objects')
    epoch=source['epoch']+at
    y=paths([sats[idx[i]] for i in names],[epoch])[0]*1000
    if not np.isfinite(y).all():raise ValueError('Satellite outside SGP4 domain')
    return y,[objects[idx[i]] for i in names]

@njit(cache=True)
def sweep(cloud,others,limit,times=None):
    """Rank by chord miss, retain every interval that could enter the screen."""
    score=np.full(others.shape[1],np.inf)
    candidates=[]
    for k in range(len(cloud)-1):
        dt=60. if times is None else times[k+1]-times[k]
        for i in range(others.shape[1]):
            for j in range(cloud.shape[1]):
                x=others[k,i,0]-cloud[k,j,0]
                y=others[k,i,1]-cloud[k,j,1]
                z=others[k,i,2]-cloud[k,j,2]
                dx=others[k+1,i,0]-cloud[k+1,j,0]-x
                dy=others[k+1,i,1]-cloud[k+1,j,1]-y
                dz=others[k+1,i,2]-cloud[k+1,j,2]-z
                u=min(1.,max(0.,-(x*dx+y*dy+z*dz)/max(1.e-24,dx*dx+dy*dy+dz*dz)))
                m=(x+u*dx)**2+(y+u*dy)**2+(z+u*dz)**2
                if m<score[i]**2:score[i]=np.sqrt(m)
                if not np.isfinite(m):continue
                a=b=0.
                for p in range(3):
                    chord=(others[k+1,i,p]-cloud[k+1,j,p])-(others[k,i,p]-cloud[k,j,p])
                    a+=(dt*(others[k,i,p+3]-cloud[k,j,p+3])-chord)**2
                    b+=(dt*(others[k+1,i,p+3]-cloud[k+1,j,p+3])-chord)**2
                if np.sqrt(m)<=limit+4/27*(np.sqrt(a)+np.sqrt(b))+1e-8:
                    candidates.append((i,j,k))
    return score,candidates

def neighbors(source,epoch,t,cloud,exclude,limit,bodies=None):
    from orbital_lab.contacts import entry
    from orbital_lab.conjunction import interpolate
    stamp,sats,objects,_=population(source['snapshot'])
    ids=[i for i,o in enumerate(objects) if o['id'] not in exclude]
    ranking=[];hits={};invalid=0;partial=0;entries={}
    radii=[b.get('radius_m',0.) for b in bodies] if bodies else [0.]*cloud.shape[1]
    def radius(i):
        return source.get('radii',{}).get(objects[i]['id'],source['radius'])
    max_radius=max([source['radius'],*source.get('radii',{}).values()])
    search=max(limit,(max_radius+max(radii,default=0.))/1000)
    for start in range(0,len(ids),384):
        part=ids[start:start+384]
        y=paths([sats[i] for i in part],epoch+t)
        scores,candidates=sweep(cloud,y,search,t)
        partial+=int(np.sum(np.isfinite(scores)&~np.isfinite(y[:,:,0]).all(0)))
        for i,j,k in candidates:
            dt=t[k+1]-t[k]
            index=part[i]
            a,b=y[k,i]-cloud[k,j],y[k+1,i]-cloud[k+1,j]
            miss,u,v=refine(a,b,dt)
            bound=(radii[j]+radius(index))/1000
            if radii[j]>0 and miss<=bound and np.linalg.norm(a[:3])>bound:
                first=entry(a,b,dt,bound)
                if first is not None:
                    entries[index]=min(entries.get(index,np.inf),t[k]+dt*first)
            if miss<=limit and (index not in hits or miss<hits[index]['km']):
                hits[index]=dict(km=miss,t=t[k]+dt*u,fragment=j,speed=v,id=objects[index]['id'],
                    name=objects[index]['name'],position=interpolate(y[k,i],y[k+1,i],dt,u)[:3].tolist())
        ranking.extend((d,i) for d,i in zip(scores,part) if np.isfinite(d))
        invalid+=int((~np.isfinite(scores)).sum())
    ranking.sort(key=lambda pair:(entries.get(pair[1],np.inf),pair[1] not in hits,hits.get(pair[1],{}).get('km',pair[0])))
    chosen=[i for _,i in ranking[:DISPLAY]]
    records=[dict(objects[i],mass=source.get('masses',{}).get(objects[i]['id'],source['mass']),
                  radius_m=radius(i),area=.01,catalogue=True) for i in chosen]
    meta=dict(eligible=len(ids),unavailable=invalid,partial=partial,shown=len(chosen),within=len(hits),
              fetched=stamp,snapshot=source['snapshot'],epoch=epoch,
              closest=sorted(hits.values(),key=lambda h:h['km']))
    return (paths([sats[i] for i in chosen],epoch+t) if chosen else np.empty((len(t),0,6))),records,meta
