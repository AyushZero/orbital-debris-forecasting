"""Reproducible integration checks, using development panels and synthetic states only."""
from pathlib import Path
from time import perf_counter
import argparse,hashlib,json,platform
import torch
import numpy as np
import pandas as pd
from orbital_lab.engine import BASE,PARENTS,MODELS,Tracked,records,DAY,tracked
from orbital_lab.scenario import scenario,settings,encode
from orbital_lab.fragmentation import simulate,release,calibration,reconstruct_demo
from orbital_lab.conjunction import screen,fixture
from research.encounter import analyze

def replay():
    a=pd.read_csv('results/attribution-v1/paired.csv',dtype={'id':str})
    b=pd.read_csv('results/r3-v1/objects.csv',dtype={'id':str})
    results=[]
    for parent in PARENTS:
        rows=[r for r in records() if r['cloud']==parent]
        p=Tracked(rows)
        for h in (30,90,180):
            k=np.flatnonzero([str(h) in r['targets'] for r in rows])
            ids=np.array(p.ids)[k]
            with np.load(BASE/f'sync_{h}d.npz') as data:
                index=pd.Index(data['ids']).get_indexer(ids)
                assert min(index)>=0
                truth=data['reference'][index,:3]
            for name in MODELS:
                pred=p.at(name,[rows[0]['issue']+h*DAY])[0,k,:3]
                df=b if name=='least_squares' else a
                expected=df[(df.h==h)&(df.panel=='sync')].set_index('id').loc[ids,name].values
                z=np.nan_to_num(np.linalg.norm(pred-truth,axis=1),nan=20000)
                results.append(dict(parent=parent,h=h,model=name,n=len(k),
                    max_error_difference_m=float(np.max(abs(expected-z))*1000)))
    assert sum(r['n'] for r in results)==4945*4
    assert max(r['max_error_difference_m'] for r in results)<1
    return results

def convergence():
    t=np.arange(0,10801,15.)
    c=settings(dict(mode='synthetic'))
    coarse=simulate(c,t[::4],10.)[0]
    fine=simulate(c,t,5.)[0]
    assert np.array_equal(np.isfinite(coarse),np.isfinite(fine[::4]))
    diff=1000*np.linalg.norm(coarse[:,:,:3]-fine[::4,:,:3],axis=2)
    p,t0,_=tracked(c['parent'],64,7)
    result=dict(max_position_change_m=np.nanmax(diff))
    for mode,y,limit,skip in [('tracked',p.at('shared',t0+t),25.,0),('synthetic',fine,2.,600)]:
        def hits(stride):
            return {(r['i'],r['j']):r for r in screen(y[::stride],t[::stride],limit,skip)}
        a,b=hits(4),hits(1)
        assert a and set(a)==set(b)
        result[mode]=dict(pairs=len(a),max_miss_change_m=max(abs(a[k]['km']-b[k]['km'])*1000 for k in a),
                          max_time_change_s=max(abs(a[k]['t']-b[k]['t']) for k in a))
    return result

def run(folder):
    torch.set_num_threads(1)
    folder.mkdir(exist_ok=False,parents=True)
    def save(name,obj):
        with (folder/(name+'.json')).open('xb') as f:f.write(encode(obj))
    begin=perf_counter()
    save('replay',replay())
    save('numerics',convergence())
    trials=[]
    for parent in PARENTS:
        for seed in range(20):
            *_,r=release(seed,64,1000,200000,parent)
            assert r['residual_kg']>=0 and r['kinetic_J']<=200000.00001 and r['momentum_residual']<1e-8
            trials.append(dict(seed=seed,parent=parent,**r))
    save('spread',trials)
    tests=[]
    for c in [dict(mode='tracked'),dict(mode='synthetic',threshold=2.),dict(mode='encounter'),
              dict(mode='synthetic',altitude=320,density=2.,hours=24,threshold=1.)]:
        tic=perf_counter()
        result=scenario(c)
        raw=encode(result)
        elapsed=perf_counter()-tic
        assert raw==encode(scenario(result['config']))
        tests.append(dict(config=result['config'],seconds=elapsed,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
            invalid_last=result['states'][-1].count(None),passes=len(result['hits'])))
    save('performance',tests)
    risk=[]
    for edge,rho in [(False,0.),(False,.7),(True,0.)]:
        a=analyze(fixture(edge,rho),samples=131072,seed=505)
        lo,hi=a['finite_window']['interval95']
        risk.append(dict(edge=edge,rho=rho,inside=lo<=a['plane_probability']<=hi,**a))
    save('risk',risk)
    # Repeat all 12 archived reference integrals without writing to the R5 folder.
    from research import r5_encounters
    import sys
    old=r5_encounters.OUT
    class Inputs:
        def __truediv__(self,name):
            return (folder if name=='cara.csv' else old)/name
    r5_encounters.OUT=Inputs()
    try:r5_encounters.cara()
    finally:r5_encounters.OUT=old
    assert pd.read_csv(folder/'cara.csv').passed.all()
    save('inverse',[reconstruct_demo(noise=noise) for noise in (0.,10.,50.)])
    files=[p for p in folder.iterdir() if p.is_file()]
    files.extend([p for p in Path('orbital_lab').rglob('*') if p.is_file() and '__pycache__' not in p.parts])
    files.extend([Path('tests/test_orbital_lab.py'),Path('Start-OrbitLab.ps1')])
    save('checksums',dict(python=platform.python_version(),elapsed_s=perf_counter()-begin,
         sha256={p.as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=Path('results/integration-v1/validation'))
    run(parser.parse_args().out)
