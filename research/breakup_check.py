"""Independent source-level breakup comparison. No external executable or event data.

Stansbery et al. (2008) pp. 3-4, spacecraft >11 cm.
ESA NASA-breakup-model-cpp ddd96572eb54a7a6402f9279adfdc96e4f8d36f7
Breakup.cpp lines 149-153 combines draws instead of densities.
Apply the same project-specific budget policy to both for attribution.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import ndtr
from scipy.stats import kstest
from orbital_lab.fragmentation import release,yield_law
from research.cloud_area_synthetic import draw

# kg, kg, m/s, J. Controlled budgets only.
CASES={'explosion':(1000,None,None,1e6),'partial':(1000,1,5000,1e6),
       'catastrophic':(1000,10,10000,1e6)}


def coefficients(size):
    x=np.log10(size)
    if not np.all((size>=.11)&(size<=2)):raise ValueError('Outside size band')
    return (.78+.4*x,np.where(x>=0,-.95,-.6-.318*(x+1.1)),
            np.where(x>=-.3,.3,.36+.2*x),
            np.where(x<=-.7,-1.2,np.where(x>=-.1,-2,-1.2-1.333*(x+.7))),
            np.maximum(.3,np.minimum(.5,-x)))


def cdf(size,area):
    p,a,b,c,d=coefficients(size)
    x=np.log10(area)
    return p*ndtr((x-a)/b)+(1-p)*ndtr((x-c)/d)


def sample(rng,n,exp,weighted):
    exponent=1.6 if exp else 1.71
    size=.11*(1-rng.random(n)*(1-(.11/2)**exponent))**(-1/exponent)
    p,a,b,c,d=coefficients(size)
    if weighted:
        x=p*rng.normal(a,b)+(1-p)*rng.normal(c,d)
    else:
        sel=rng.random(n)<p
        x=rng.normal(np.where(sel,a,c),np.where(sel,b,d))
    return size,10**x


def independent(seed,case,weighted):
    target,projectile,v,budget=CASES[case]
    total=target+(projectile or 0)
    exp=projectile is None
    if exp:
        mass=total
        expected=6*(.11**-1.6-2**-1.6)
    else:
        partial=projectile*v*v<80000*target
        mass=projectile*v*v/1e6 if partial else total
        expected=.1*mass**.75*(.11**-1.71-2**-1.71)
    n=min(256,int(expected+.5))
    rng=np.random.default_rng(seed)
    for trial in range(201):
        if trial and trial%25==0:n//=2
        length,area=sample(rng,n,exp,weighted)
        m=.556945*length**2.0047077/area
        if m.sum()<=min(mass,total):break
    else:raise ArithmeticError('Budget infeasible')
    direction=rng.standard_normal((n,3))
    direction/=np.linalg.norm(direction,axis=1)[:,None]
    mu=.2*np.log10(area)+1.85 if exp else .9*np.log10(area)+2.9
    dv=direction*10**rng.normal(mu,.4)[:,None]
    if n:dv-=m@dv/m.sum()
    kinetic=.5*np.sum(m[:,None]*dv**2)
    if kinetic>budget:dv*=np.sqrt(budget/kinetic)
    return m,length,area,dv,expected


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    n=100000
    size,area=draw(np.random.default_rng(142),n)
    u=(1-(.11/size)**1.71)/(1-(.11/2)**1.71)
    tests={'length':kstest(u,'uniform').statistic,'conditional':kstest(cdf(size,area),'uniform').statistic}
    assert max(tests.values())<.006
    l,a=sample(np.random.default_rng(142),n,False,True)
    tests['weighted_vs_mixture']=kstest(cdf(l,a),'uniform').statistic
    print('CDF distances',tests)
    pd.DataFrame([tests]).to_csv(out/'raw.csv',index=False,mode='x')
    rows=[]
    for case,(target,projectile,speed,budget) in CASES.items():
        law=yield_law(target,projectile,speed)
        total=target+(projectile or 0)
        assert law['regime']==case
        for seed in range(512):
            m,l,a,dv,info=release(seed,256,total,budget,law=law)
            ref=independent(seed,case,False)
            np.testing.assert_allclose(law['expected'],ref[-1],rtol=1e-12)
            # Rounded slopes in the historical prior extend up to 0.0002 dex past a knot.
            alt=independent(seed,case,True)
            for name,(mass,size,area,v) in [('project',(m,l,a,dv)),('paper',ref[:4]),('weighted',alt[:4])]:
                assert len(mass)<=256 and mass.sum()<=total
                if case=='partial':assert mass.sum()<=law['effective_kg']
                np.testing.assert_allclose(mass*area,.556945*size**2.0047077)
                momentum=np.linalg.norm(mass@v)
                energy=.5*np.sum(mass[:,None]*v*v)
                assert momentum<1e-7 and energy<=budget*(1+1e-12)
                rows.append(dict(case=case,seed=seed,model=name,expected=law['expected'],
                    resolved=len(size),kg=mass.sum(),momentum=momentum,energy=energy,
                    limited=energy>=budget*(1-1e-12),low_area=int((area<.02).sum()),
                    high_area=int((area>.2).sum()),speed50=np.median(np.linalg.norm(v,axis=1)) if len(v) else np.nan))
    d=pd.DataFrame(rows)
    d.to_csv(out/'releases.csv',index=False,mode='x')
    g=d.groupby(['case','model'])
    q=g[['expected','resolved','kg','limited','speed50']].mean()
    q['low_fraction']=g.low_area.sum()/g.resolved.sum()
    q['high_fraction']=g.high_area.sum()/g.resolved.sum()
    q['max_momentum']=g.momentum.max()
    q.to_csv(out/'summary.csv',mode='x')
    print(q.round(4).to_string())
    for case in CASES:
        for feature in ['resolved','kg','speed50','low_fraction','high_fraction']:
            v=q.loc[case,feature]
            assert abs(v.project-v.paper)<=.01*max(1,abs(v.paper)),(case,feature,v)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    run(cli.parse_args().out)
