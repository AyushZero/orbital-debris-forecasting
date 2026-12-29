"""Historical analog paths. All library days, including each forecast tail, precede 2006."""
import argparse,hashlib
from pathlib import Path
from datetime import date,timedelta
import numpy as np
from concurrent.futures import ProcessPoolExecutor

ROOT=Path('results')
FIRST=int(np.datetime64('1960-01-01').astype(int))
STOP=int(np.datetime64('2006-01-01').astype(int))
SPAN=185
MEMBERS=7


def descriptors(days,archive):
    # Completed UTC days only. All features are dimensionless.
    x=np.asarray([[archive[int(t)-j] for j in range(1,163)] for t in days],float)
    f=x[:,:,0]
    ap=x[:,:,1:].mean(2)
    if np.any(f<=0) or np.any(ap<0):raise ValueError('Invalid weather')
    return np.column_stack([*[np.log(f[:,:n].mean(1)) for n in (7,27,81)],
                np.log(f[:,:81].mean(1)/f[:,81:].mean(1)),
                *[np.log1p(ap[:,:n].mean(1)) for n in (7,27)]])


def season(days):
    return np.array([(date(1970,1,1)+timedelta(days=int(t))).timetuple().tm_yday for t in days])


def support(days,lib,archive):
    """Flag individual driver extrapolation beyond the historical seasonal range."""
    x=descriptors(days,archive)
    features=lib['features']
    calendar=lib['season']
    result=[]
    for d,row in zip(season(days),x):
        gap=np.abs(calendar-d)
        pool=features[np.minimum(gap,366-gap)<=30]
        result.append((row<pool.min(0))|(row>pool.max(0)))
    return np.array(result)


def select(days,lib,archive):
    days=np.asarray(days,dtype=int)
    if np.any(days<STOP):raise ValueError('Library overlaps forecast dates')
    idx=lib['index']
    if idx.min()<FIRST or idx.max()+SPAN>STOP:raise ValueError('Bad library dates')
    query=descriptors(days,archive)
    anchor=season(days)
    picks=[]
    for d,q in zip(anchor,query):
        delta=abs(lib['season']-d)
        gap=np.minimum(delta,366-delta)
        score=np.sum(((lib['features']-q)/lib['sd'])**2,axis=1)+(gap/30.)**2
        score[gap>30]=np.inf
        chosen=[]
        for _ in range(MEMBERS):
            k=np.argmin(score)
            if not np.isfinite(score[k]):raise ValueError('Insufficient independent windows')
            chosen.append(idx[k])
            score[abs(idx-idx[k])<SPAN]=np.inf
        picks.append(chosen)
    return np.array(picks)


def block(args):
    # Match cloud_atmosphere.profiles exactly, retaining the dates failing its
    # finite/decreasing checks so we can exclude whole affected library windows.
    import pymsis
    days,drv,heights,path=args
    if path.exists():return
    i,j,k,l=np.indices((len(days),len(heights),4,4)).reshape(4,-1)
    dates=days.astype("datetime64[D]").astype("datetime64[s]")
    rho=pymsis.calculate(dates[i],90.*l,-67.5+45*k,heights[j],f107s=drv[i,0],
        f107as=drv[i,1],aps=np.repeat(drv[i,2:3],7,axis=1),version=2.0)[:,0]
    log=np.log(rho.astype(float).reshape(len(days),len(heights),-1).mean(-1))
    np.save(path,log)


def build(out):
    from research.cloud_atmosphere import drivers,weather,HEIGHTS
    out.mkdir(parents=True,exist_ok=False)
    archive=weather()[0]
    starts=np.arange(FIRST,STOP-SPAN+1)
    pieces=[]
    jobs=[]
    for start in range(FIRST,STOP,365):
        days=np.arange(start,min(start+365,STOP))
        pieces.append(descriptors(days[days<=STOP-SPAN],archive) if days[0]<=STOP-SPAN else None)
        jobs.append((days,drivers(days,archive),HEIGHTS,out/f'block_{start}.npy'))
    with ProcessPoolExecutor(6) as pool:
        for i,_ in enumerate(pool.map(block,jobs)):
            if i%6==0:print(i,flush=True)
    log=np.vstack([np.load(j[-1]) for j in jobs])
    bad=(~np.isfinite(log).all(1))|(np.diff(log,axis=1)>=0).any(1)
    print('Invalid profile dates',np.flatnonzero(bad)+FIRST,flush=True)
    ok=np.convolve(bad.astype(int),np.ones(SPAN,dtype=int),'valid')==0
    x=np.concatenate([a for a in pieces if a is not None])
    assert len(x)==len(starts)
    np.savez(out/'library.npz',index=starts[ok],features=x[ok],sd=x[ok].std(0),season=season(starts[ok]),
             log=log,heights=HEIGHTS,invalid=np.flatnonzero(bad)+FIRST)
    (out/'gfz.sha256').write_text(hashlib.sha256(Path('data/raw/gfz-energy-v2.txt').read_bytes()).hexdigest())


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    build(cli.parse_args().out)
