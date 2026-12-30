"""Controlled checks of cloud coherence, phase averaging and numerical resolution."""
from pathlib import Path
import numpy as np
import pandas as pd
from research.cloud_exposure import circle,period,R,exposure,counts,RADII


def circular(t,orbits):
    out=[]
    for h,i,o,f in orbits:
        p=circle(t,[h,i,o,f])
        v=circle(t,[h,i,o,f+90])*2*np.pi/period(h)
        out.append(np.column_stack([p,v]))
    return np.stack(out,axis=1)


def controls():
    probe=[550,53,0,0]
    t=np.arange(-3240.,3241,15.)
    fixtures=[probe,[550,53,0,180],[550,127,180,0],[550,53,0,90]]
    x=exposure(t,circular(t,fixtures),[probe])
    analytic=2*np.arcsin(RADII/(2*(R+550)))/np.pi
    for k in ('random_target','mixed'):
        np.testing.assert_allclose(x[k][0],np.tile(analytic,(4,1)),atol=1e-10)
    np.testing.assert_allclose(x['fixed'][0,0],1,atol=1e-11)
    np.testing.assert_allclose(x['fixed'][0,[1,3]],0,atol=1e-11)
    np.testing.assert_allclose(x['fixed'][0,2],analytic,rtol=1e-4)
    return x


def run(out):
    controls()
    out.mkdir(exist_ok=False)
    rng=np.random.default_rng(2027)
    phases=np.arange(0.,360.,15.)
    targets=[[550,53,0,p] for p in phases]+[[550,98,45,p] for p in phases]
    rows=[]
    for mode in ['coherent','dispersed']:
        h=rng.uniform(520,580,256)
        inc=rng.normal(53,.3,256)
        node=rng.normal(0,.4,256)
        phi=rng.normal(0,.5,256) if mode=='coherent' else rng.uniform(0,360,256)
        truth=np.column_stack((h,inc,node,phi))
        biased=truth.copy()
        if mode=='dispersed':
            biased[:,3]=rng.uniform(0,360,len(h))
        results={}
        for name,objects,dt,n in [('truth',truth,3,2048),('nominal',biased,15,512),('fine',biased,5,1024)]:
            t=np.arange(-3240.,3240.1,dt)
            results[name]={k:counts(v) for k,v in exposure(t,circular(t,objects),targets,n=n).items()}
        for k,value in results['nominal'].items():
            delta=abs(value-results['fine'][k])
            err=abs(value-results['truth']['fixed'])
            for j,r in enumerate(RADII):
                rows.append(dict(mode=mode,model=k,radius=r,mae=err[:,j].mean(),max_change=delta[:,j].max()))
    d=pd.DataFrame(rows)
    print(d.round(6).to_string(index=False))
    d.to_csv(out/'synthetic.csv',index=False)
    s=d[d.radius==150].pivot(index='mode',columns='model',values='mae')
    assert s.loc['coherent','fixed']<s.loc['coherent','mixed']
    assert s.loc['dispersed','mixed']<s.loc['dispersed','fixed']


if __name__=='__main__':
    run(Path('results/exposure-synthetic-v1'))
