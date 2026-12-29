"""Research-only conditional spacecraft release over 0.11–2 m.

Resolve the rounded expected count or fail explicitly. A rejected cloud is
never silently thinned. Residual material co-moves in the centre-of-mass frame.
This conditioning changes the size, A/m and speed distributions.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from orbital_lab.fragmentation import yield_law
from research.cloud_area import mixture


def resolved(seed,target,energy,projectile=None,speed=None,*,max_attempts=100,max_count=100000):
    if (projectile is None)!=(speed is None):
        raise ValueError('Collision needs projectile mass and relative speed')
    values=[target,energy]+([] if projectile is None else [projectile,speed])
    if not np.isfinite(values).all() or min(values)<=0 or max_attempts<1:
        raise ValueError('Expected positive finite masses, energy, speed and attempts')
    total=target+(projectile or 0.)
    if projectile is not None and energy>.5*(target/total)*projectile*speed**2:
        raise ValueError('Budget exceeds centre-of-mass kinetic energy')
    law=yield_law(target,projectile,speed)
    budget=min(total,law['effective_kg']) if law['regime']=='partial' else total
    n=int(law['expected']+.5)
    if n>max_count:raise ValueError('Count exceeds resource limit')
    exp=law['regime']=='explosion'
    power=1.6 if exp else 1.71
    rng=np.random.default_rng(seed)
    for attempt in range(1,max_attempts+1):
        length=(.11**-power+rng.random(n)*(2**-power-.11**-power))**(-1/power)
        w,a,b,c,d=mixture(length)
        first=rng.random(n)<w
        am=10**rng.normal(np.where(first,a,c),np.where(first,b,d))
        m=.556945*length**2.0047077/am
        if m.sum()<=budget:break
    else:
        raise ArithmeticError('No full-count release within the mass budget and attempt limit')
    u=rng.normal(size=(n,3))
    u/=np.linalg.norm(u,axis=1)[:,None]
    slope,offset=(.2,1.85) if exp else (.9,2.9)
    dv=u*10**rng.normal(slope*np.log10(am)+offset,.4)[:,None]
    if n:dv-=m@dv/m.sum()
    requested=.5*np.sum(m[:,None]*dv**2)
    if requested>energy:dv*=np.sqrt(energy/requested)
    kinetic=.5*np.sum(m[:,None]*dv**2)
    residual=total-m.sum()
    momentum=np.linalg.norm(m@dv)
    if not (residual>=0 and kinetic<=energy*(1+1e-12) and
            momentum<=1e-11*max(1,np.sum(m*np.linalg.norm(dv,axis=1)))):
        raise ArithmeticError('Conservation error')
    return m,length,am,dv,dict(law=law,attempt=attempt,requested_J=requested,energy_J=kinetic,
                                residual_kg=residual,momentum=momentum)


def run(out):
    from research.breakup_check import CASES
    out.mkdir(parents=True,exist_ok=False)
    rows=[]
    for case,(target,projectile,speed,energy) in CASES.items():
        for seed in range(512):
            row=dict(case=case,seed=seed,expected=yield_law(target,projectile,speed)['expected'])
            try:
                m,l,a,v,info=resolved(seed,target,energy,projectile,speed)
            except ArithmeticError as exc:
                if not str(exc).startswith('No full-count'):raise
                row.update(success=False)
            else:
                row.update(success=True,count=len(m),kg=m.sum(),limited=info['requested_J']>energy,
                           speed50=np.median(np.linalg.norm(v,axis=1)),low_area=(a<.02).mean(),
                           **{k:z for k,z in info.items() if k!='law'})
            rows.append(row)
    df=pd.DataFrame(rows)
    df.to_csv(out/'releases.csv',mode='x',index=False)
    print(df.groupby('case')[['success','count','kg','attempt','speed50','low_area']].mean())


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    run(cli.parse_args().out)
