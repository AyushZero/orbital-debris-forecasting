"""Temporal transfer of frozen weather scenarios. No debris data or outcome fitting."""
import argparse
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import pymsis
from research.common_weather import select, support, FIRST
from research.cloud_atmosphere import drivers, weather
from research.transfer_fetch import RAW

HORIZONS=(30,90,180)
LIB=Path('results/common-weather-v2')


def calendar(blocked):
    candidates=np.array([f'{y}-{m}-01' for y in range(2006,2027) for m in ('01','07')],
                         dtype='datetime64[D]').astype(int)[1:-1]
    return candidates[~np.isin(candidates[:,None]+np.arange(180),blocked).any(1)]


def score(members,truth):
    x=np.asarray(members,float)
    if x.ndim!=1 or not np.isfinite(x).all() or not np.isfinite(truth):
        raise ValueError('Invalid exposure')
    error=np.logaddexp.reduce(x)-np.log(len(x))-truth
    crps=np.abs(x-truth).mean()-.5*np.abs(x[:,None]-x).mean()
    return dict(crps=crps,error=error,mae=abs(error),covered=int(x.min()<=truth<=x.max()),
                below=int(truth<x.min()),above=int(truth>x.max()),width=np.ptp(x))


def simulate(drv,times,lon,lat,height):
    # driver matrix (scenarios, days, 3), sampling arrays (days, points)
    f,avg,ap=np.moveaxis(np.repeat(drv,times.shape[1],axis=1).reshape(-1,3),1,0)
    coords=[np.tile(x.ravel(),len(drv)) for x in (times,lon,lat,height)]
    rho=pymsis.calculate(*coords,f107s=f,f107as=avg,aps=np.repeat(ap[:,None],7,axis=1),
                         version=2.0)[:,0].astype(float)
    if (rho<=0).any():
        raise ValueError('Invalid density')
    return rho.reshape(len(drv),*times.shape).mean(-1)


def samples():
    from research.cloud_alt_data import observations
    tracks={}
    for source,day,sec,lon,lat,h,rho in observations(RAW,RAW):
        keep=np.where((sec>=0)&(sec<86400)&(rho>0)&(rho<1e-8)&(h>200)&(h<650)&
                      (abs(lat)<=90)&(abs(lon)<=360))[0]
        if len(keep)<80 or np.ptp(sec[keep])<18*3600:
            continue
        k=keep[np.linspace(0,len(keep)-1,80,dtype=int)]
        if day in tracks.setdefault(source,{}):
            raise ValueError('Duplicate date')
        tracks[source][day]=((day*86400+sec[k]).astype('datetime64[s]'),lon[k],lat[k],h[k],rho[k])
    return tracks


def paths(day,starts,archive):
    offsets=np.arange(180)
    past=drivers(day+np.arange(-26,1),archive).mean(0)
    analog=[drivers(t+offsets,archive) for t in starts]
    return np.stack([*analog,np.tile(past,(180,1))])


def eligible(offsets,horizon,cadence):
    t=offsets[offsets<horizon]
    return len(t)>=horizon/(2*cadence) and t.min()<=14 and t.max()>=horizon-15


def run(out,mode):
    out.mkdir(exist_ok=False,parents=True)
    if hashlib.sha256(Path('data/raw/gfz-energy-v2.txt').read_bytes()).hexdigest()!=(LIB/'gfz.sha256').read_text():
        raise ValueError('Weather archive changed')
    archive=weather()[0]
    with np.load('results/cloud-density-v1/profiles.npz') as prior:
        dates=calendar(prior['days'])
    with np.load(LIB/'library.npz') as lib:
        starts=select(dates,lib,archive)
        flags=support(dates,lib,archive).any(1)
        log=lib['log'][:,14]
    np.savez(out/'origins.npz',days=dates,starts=starts,flags=flags)
    tracks={'MSIS450':{}} if mode=='fixed' else samples()
    rows=[]
    daily=[]
    for day,picks,flag in zip(dates,starts,flags):
        frozen=paths(day,picks,archive)
        timespan=day+np.arange(180)
        issue=str(np.datetime64(int(day),'D'))
        drv=np.concatenate([frozen,drivers(timespan,archive)[None]])
        for name,data in tracks.items():
            if name=='MSIS450':
                t=np.arange(180)
                lat,lon=np.meshgrid(-67.5+45*np.arange(4),90*np.arange(4),indexing='ij')
                coords=[np.repeat(timespan.astype('datetime64[D]').astype('datetime64[s]')[:,None],16,axis=1),
                        *[np.tile(a.ravel(),(180,1)) for a in (lon,lat)],np.full((180,16),450.)]
                ref=simulate(drv[-2:],*coords)
                predicted=np.vstack([np.exp(log[picks[:,None]-FIRST+t]),ref])
                truth=ref[-1]
            else:
                t=np.array([i for i,d in enumerate(timespan) if d in data],dtype=int)
                if not len(t):
                    continue
                *coords,obs=[np.stack(a) for a in zip(*(data[day+i] for i in t))]
                truth=obs.mean(1)
                predicted=simulate(drv[:,t],*coords)
            if not np.isfinite(predicted[:-1]).all():
                raise ValueError('Invalid prospective density')
            for i,k in enumerate(t):
                daily.append([name,issue,k,truth[i],*predicted[:,i]])
            for h in HORIZONS:
                cadence={'MSIS450':1,'GRACE-A':3,'Swarm-B':6}[name]
                if not eligible(t,h,cadence):
                    continue
                mask=(t<h)&np.isfinite(truth)
                if not eligible(t[mask],h,cadence):
                    continue
                values=np.log(predicted[:,mask].mean(1))
                target=np.log(truth[mask].mean())
                for model,x in [('analog',values[:7]),('persistent',values[7:8]),('realized',values[8:])]:
                    if model=='realized' and not np.isfinite(x).all():
                        continue
                    rows.append(dict(source=name,issue=issue,h=h,n=sum(mask),outside=flag,model=model,
                                     truth=target,**score(x,target)))
    pd.DataFrame(daily,columns=['source','issue','offset','truth',*[f'a{i}' for i in range(7)],
                                'persistent','realized']).to_csv(out/'daily.csv',index=False)
    frame=pd.DataFrame(rows)
    frame.to_csv(out/'scores.csv',index=False)
    summary=frame.groupby(['source','h','model']).agg(dates=('issue','size'),crps=('crps','mean'),
        mae=('mae','mean'),bias=('error','mean'),coverage=('covered','mean'),low=('below','sum'),high=('above','sum'))
    summary.to_csv(out/'summary.csv')
    print(summary.round(4))
    paired=frame.pivot(index=['source','h','issue'],columns='model',values=['crps','mae'])
    checks=[]
    for (source,h),g in paired.groupby(level=[0,1]):
        years=g.index.get_level_values('issue').str[:4]
        for metric in ('crps','mae'):
            delta=g[metric].analog-g[metric].persistent
            for year in years.unique():
                checks.append([source,h,metric,year,delta[years!=year].mean()])
    pd.DataFrame(checks,columns=['source','h','metric','excluded','delta']).to_csv(out/'stability.csv',index=False)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--mode',choices=['fixed','track'],required=True)
    run(**vars(cli.parse_args()))
