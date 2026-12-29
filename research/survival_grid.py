"""Family-excluded sustained-rate crossing thresholds. No position decisions."""
import argparse,json,time
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from numba import njit,prange
from research.geometry_drag import _integrate
from research.drag_rates import fit,predict,NAMES
from research.decay_audit import cache,cohorts,FOLDS,H

ROOT=Path('results')
GRID=np.arange(-24,25)/8.
UNIT=len(GRID)//2


@njit(parallel=True,cache=True)
def _batch(s,z,days,frac,starts,logs,cos,rows,indices,steps,out,done,prior,weather):
    for j in prange(len(rows)):
        i=rows[j]
        trial=z[i:i+1].copy()
        trial[0,1]*=2.**GRID[indices[j]]
        y=_integrate(s[i:i+1],trial,days[i:i+1],frac[i:i+1],starts[i:i+1],
                     logs,cos,prior[i:i+1],True,weather,steps)
        for h in range(3):
            out[j,h]=np.isnan(y[0,h,0])
        done[j]=True


def crossings(s,z,days,frac,starts,logs,cos,rows,indices,steps,prior=None):
    # Worker exceptions can leave part of a parallel loop unfinished. Never
    # interpret an unwritten row as a surviving orbit. Retry serially to diagnose.
    out=np.zeros((len(rows),3),dtype=bool)
    done=np.zeros(len(rows),dtype=bool)
    weather=prior is not None
    if not weather:prior=np.ones(len(s))
    args=s,z,days,frac,starts,logs,cos,rows,indices,steps,out,done,prior,weather
    _batch(*args)
    if not done.all():
        _batch.py_func(*args)
        if not done.all():raise RuntimeError('Incomplete orbit integration')
    return out


def thresholds(s,z,days,frac,starts,logs,cos,*,steps=2,check=0,prior=None):
    """Find first crossing index at each horizon. N means no crossing on the grid."""
    n=len(s)
    if prior is not None and (prior.shape!=(n,) or not np.isfinite(prior).all() or np.any(prior<=0)):
        raise ValueError('Invalid atmosphere normalizer')
    if (n==0 or s.shape!=(n,8) or z.shape!=(n,3) or days.shape!=(n,3)
        or starts.shape!=(n,) or frac.shape!=(n,) or logs.ndim!=2 or logs.shape[1]<2
        or cos.ndim!=1 or not len(cos) or not np.issubdtype(starts.dtype,np.integer)
        or not isinstance(steps,int) or steps<=0 or not all(np.isfinite(x).all() for x in (s,z,days,frac,logs,cos))
        or np.any(z[:,:2]<0) or np.any(z[:,2]<=0) or np.any((frac<0)|(frac>=1))
        or np.any(days<=0) or np.any(np.diff(days,axis=1)<=0)
        or np.any(starts<0) or np.any(days[:,-1]+frac>len(logs)-starts)):
        raise ValueError('Invalid geometry inputs')
    # Share every orbit integration across its three nested horizons.
    low=np.full((n,3),-1,dtype=np.int64)
    high=np.full((n,3),len(GRID),dtype=np.int64)
    args=s,z,days,frac,starts,logs,cos
    def probe(rows,ix):
        crossed=crossings(*args,rows,ix,steps,prior)
        if (crossed[:,:-1]&~crossed[:,1:]).any():raise ArithmeticError('Nonmonotone time')
        low[rows]=np.maximum(low[rows],np.where(crossed,-1,ix[:,None]))
        high[rows]=np.minimum(high[rows],np.where(crossed,ix[:,None],len(GRID)))
        if (high[rows]<=low[rows]).any():raise ArithmeticError('Nonmonotone multiplier')
        return crossed
    rows=np.arange(n)
    unit=probe(rows,np.full(n,UNIT))
    for k in [0,len(GRID)-1]:
        probe(rows,np.full(n,k))
    while True:
        width=high-low
        rows=np.flatnonzero(width.max(1)>1)
        if not len(rows):break
        at=width[rows].argmax(1)
        probe(rows,((high[rows,at]+low[rows,at])//2))
    if np.any(np.diff(high,axis=1)>0):raise ArithmeticError('Inconsistent threshold order')
    assert np.array_equal(high<=UNIT,unit)
    if check:
        rng=np.random.default_rng(132)
        rows=rng.choice(n,min(n,check),replace=False)
        for k in range(len(GRID)):
            brute=crossings(*args,rows,np.full(len(rows),k),steps,prior)
            np.testing.assert_array_equal(brute,high[rows]<=k)
    return high


def read(path):
    return pd.read_csv(path,dtype={'id':str})


def run(out):
    torch.set_num_threads(1)
    out.mkdir(parents=True,exist_ok=False)
    t=time.perf_counter()
    c=cache()
    cohorts(c)
    root=ROOT/'drag-rates-v3'
    prefix=read(root/'prefix.csv')
    assert np.array_equal(prefix.id,c.ids) and np.array_equal(prefix.family,c.family)
    assert np.array_equal(prefix.panel=='sync',c.sync)
    rates=read(root/'rates.csv')
    tr=rates[(rates.panel=='original')&(rates.consistent==1)]
    assert np.array_equal(tr.id,c.ids[tr.row])
    x=prefix[list(NAMES)].to_numpy()
    x=np.maximum(0,np.where(np.isfinite(x),x,x[:,1:2]))
    days=c.delta[:,None]+np.array(H)
    assert tuple(H)==(30,90,180)
    unit=read(ROOT/'geometry-v3/exits.csv').pivot(index='row',columns='h',values='geometry').to_numpy()
    logs=c.dynamic.log.numpy()
    def compute(k,z):
        return thresholds(c.s.numpy()[k],z,days[k],c.f.numpy()[k],c.loc.numpy()[k]*185,
                          logs,c.dynamic.cos.numpy(),check=48)
    def save(tag,k,cut):
        tab=prefix.iloc[k][['row','id','cloud','family','panel']].copy()
        for j,h in enumerate(H):tab[str(h)]=cut[:,j]
        tab.to_csv(out/(tag+'.csv'),index=False,mode='x')
        print(tag,len(k),'elapsed',round(time.perf_counter()-t,1),flush=True)
    z=prefix[['dynamic_start','dynamic_end','dynamic_tau']].to_numpy()
    for held in FOLDS:
        k=np.flatnonzero(c.family==held)
        model=json.loads((root/(held+'.json')).read_text())
        assert set(model['train_ids']).isdisjoint(c.ids[k]) and model['continuous']
        np.testing.assert_allclose(predict(x[k],model['weights']['dynamic']).numpy(),z[k],atol=1e-13)
    cut=compute(np.arange(len(z)),z)
    np.testing.assert_array_equal(cut<=UNIT,unit)
    save('outer',np.arange(len(z)),cut)
    for train in FOLDS:
        a=tr[tr.family==train]
        k=np.flatnonzero((c.family!=train)&~c.sync)
        assert set(a.id).isdisjoint(c.ids[k])
        w=fit(a,x,True)
        (out/(train+'.json')).write_text(json.dumps(dict(training=sorted(a.id.unique()),weights=w.tolist())))
        save('from_'+train,k,compute(k,predict(x[k],w).numpy()))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    run(cli.parse_args().out)
