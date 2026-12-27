"""Frozen development ensembles. Every target and calibration row uses its outer fold's weights."""
import json,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import torch
from research.r3_score import ROOT,restore,FOLDS,H,cache,decode
from research.cloud_density import integrate,R
from research.cloud_panel import OUT as BASE

OUT=Path('results/r5-v1')

def path_file(fold,h):
    # Match R3's extra GP-epoch row integration grid for Cosmos-1408.
    suffix='_aligned' if fold=='cosmos1408' and h>30 else ''
    return OUT/f'{fold}_{h}{suffix}.npz'

def noise(days,ids):
    # Same calendar path across parents and both panels. One fragment effect per ID.
    rng=np.random.default_rng(505)
    _,ix=np.unique(ids,return_inverse=True)
    area=rng.normal(size=(12,ix.max()+1))[:,ix]
    state=rng.normal(size=(12,len(ids),2))
    weather=rng.normal(size=(12,int(np.ptp(days))+185))
    a=np.exp(-1/27)
    for j in range(1,weather.shape[1]):
        weather[:,j]=a*weather[:,j-1]+np.sqrt(1-a*a)*weather[:,j]
    yield np.zeros(len(ids)),np.zeros((len(ids),2)),np.zeros(weather.shape[1])
    for i in range(12):
        for sign in (1,-1):
            yield sign*.2*area[i],sign*state[i],sign*.3*weather[i]

@torch.no_grad()
def worker(fold):
    c=cache()
    nets=restore(fold,'decay')
    dates=[]; targets=[]
    for panel in ('original','sync'):
        rows=json.loads((BASE/f'{panel}.json').read_text())
        dates.extend(int(r['times'][-1]//86400) for r in rows)
        targets.extend(r['targets'] for r in rows)
        assert list(c.ids[c.sync==(panel=='sync')])==[r['id'] for r in rows]
    dates=np.array(dates)
    calendar=np.unique(dates)
    assert np.array_equal(calendar[c.loc],dates)
    offsets=(calendar[:,None]-calendar.min()+np.arange(185)).flatten()
    def density(h,drv):
        return torch.stack([m.density(h,drv) for m in nets]).mean(0)
    for h in H:
        dest=path_file(fold,h)
        if dest.exists():continue
        tic=time.monotonic()
        d=np.zeros(len(dates))
        for g in FOLDS:
            with np.load(ROOT/f'{g}_decay_{h}.npz') as f:
                d[f['ix']]=f['d']
        k=np.flatnonzero(((c.family==fold)|c.val)&np.array([str(h) in t for t in targets]))
        test=c.family[k]==fold
        assert (c.val[k[~test]]).all() and set(c.ids[k[test]]).isdisjoint(c.ids[k[~test]])
        x=[v[k] for v in c.new]
        params=torch.stack([torch.stack(m(*x)) for m in nets])
        area=params[:,0].log().mean(0).exp()
        tau,b=params[:,1:].mean(0)
        paths=[]
        for i,(da,ds,w) in enumerate(noise(dates,c.ids)):
            env=SimpleNamespace(log=c.dynamic.log+torch.from_numpy(w[offsets,None]),
                cos=c.dynamic.cos,drv=c.dynamic.drv)
            s=c.s[k].clone()
            s[:,4]+=torch.from_numpy(ds[k,0])/(s[:,6]*R)
            ratio=torch.from_numpy(np.exp(ds[k,1]*1e-6))
            s[:,5]*=ratio
            s[:,6]*=ratio**(-2/3)
            mult=torch.from_numpy(np.exp(da[k]))
            z,live=integrate(s,s.new_tensor(d[k]),env,(c.loc[k]*185,c.f[k]),density,
                 steps=2*(h+1)+int(fold=='cosmos1408' and h>30),observed=True,
                 area=area*mult,tau=tau,initial_drag=b*mult)
            p,v,ok=decode(z)
            paths.append(np.column_stack([p,v,ok&live]))
            if i==1:print(fold,h,len(k),round(time.monotonic()-tic,2),'two paths',flush=True)
        y=np.stack(paths)
        assert np.isfinite(y).all()
        with dest.open('xb') as f:np.savez(f,k=k,test=test,y=y)
        print(fold,h,round(time.monotonic()-tic,2),flush=True)

if __name__=='__main__':
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:list(pool.map(worker,FOLDS))
