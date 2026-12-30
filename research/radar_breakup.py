"""Compare like-class breakup fits and altitude support, never radar flux."""
import numpy as np
import pandas as pd
from research.radar_selection import OUT,BREAK,PARENTS,event
from research.observed_breakup import parents,anchor,impulses,release,width,distance,scale,shape,R

# Manis et al. Figs 7-10. Inclination proxy in degrees and broad radar peaks in km.
# https://ntrs.nasa.gov/citations/20250002369 . 6 mm and above, sensor-dependent.
BANDS={'fengyun':(94,105,800,900),'iridium':(85,88,700,750),
       'cosmos2251':(72.5,75.5,700,800),'cosmos1408':(81,84,400,550)}

def below(a,e,alt):
    # Time below a radial shell, uniform in mean anomaly.
    a,e=np.broadcast_arrays(np.asarray(a,float),np.asarray(e,float))
    if not np.all((a>0)&(e>=0)&(e<1)):raise ValueError('Expected bound ellipses')
    E=np.arccos(np.clip((1-(R+alt)/a)/np.where(e>0,e,1),-1,1))
    return np.where(e==0,a<R+alt,(E-e*np.sin(E))/np.pi)

def support(x,g):
    il,iu,l,u=BANDS[g]
    inc=np.degrees(x[:,2])
    mask=(inc>=il)&(inc<=iu)
    if not mask.any():raise ValueError('No inclination overlap')
    a,e=x[mask,:2].T
    edges=np.arange(100,2050,50)
    bins=np.diff(below(a,e,edges[:,None]).mean(axis=1))
    peak=edges[bins.argmax()]
    return dict(n=len(x),selected=int(mask.sum()),peak_km=peak,hit=l<=peak<u,
                fraction=(below(a,e,u)-below(a,e,l)).mean(),low=l,high=u)

def state(df):
    return df[['a','e','i','node']].to_numpy()

def run():
    members=pd.read_csv(OUT/'members.csv')
    snapshots=pd.read_csv(BREAK/'observations.csv')
    chosen,t=parents()
    ps={g:anchor(chosen[g],t[g]) for g in PARENTS}
    rows=[]; bands=[]
    for g,p in ps.items():
        bands.append(dict(cloud=g,model='parent',seed=0,**support(np.array(p[2:])[None,:],g)))
        for label in ('30','60','120','300'):
            d=snapshots[(snapshots.cloud==g)&(snapshots.label==label)]
            bands.append(dict(cloud=g,model='gp'+label,seed=0,**support(state(d),g)))
    for seed in (41,42,43):
        dv=impulses(seed,.11)
        prior={g:release(p,dv) for g,p in ps.items()}
        for cutoff in (30,60):
            ratios={}
            for kind in ('all','medium'):
                d=members[members.age<=cutoff]
                if kind=='medium':d=d[d.rcs=='MEDIUM']
                ratios[kind]={g:width(d[d.cloud==g].a)/width(prior[g][:,0]) for g in ps}
            for g,p in ps.items():
                cloud=members[members.cloud==g]
                for model,factor in [('prior',1.),('original',scale(g,ratios['all'])),('medium',scale(g,ratios['medium']))]:
                    x=prior[g] if model=='prior' else release(p,dv*factor)
                    if cutoff==30:bands.append(dict(cloud=g,model=model,seed=seed,**support(x,g)))
                    for period,d in [('early',cloud[cloud.age<=cutoff]),('later',cloud[cloud.age>cutoff])]:
                        for k in ('all','MEDIUM','SMALL'):
                            obs=d if k=='all' else d[d.rcs==k]
                            base=dict(cloud=g,family=event(g),cutoff=cutoff,seed=seed,period=period,
                                rcs=k,n=len(obs),model=model,factor=factor)
                            if len(obs)<30:
                                rows.append(dict(**base,km=np.nan))
                                continue
                            rows.append(dict(**base,km=distance(shape(state(obs),p,0),shape(x,p,0))))
    s=pd.DataFrame(rows)
    old=pd.read_csv(BREAK/'metrics.csv')
    check=old.query('run<3 and panel=="early"').copy()
    check['model']=check.model.replace({'transfer':'original'})
    m=s.query('cutoff==30 and period=="early" and rcs=="all" and model!="medium"').merge(
        check,on=['model','cloud','seed'],validate='one_to_one')
    assert len(m)==24
    np.testing.assert_allclose(m.km,m.joint_km,atol=1e-8)
    s.to_csv(OUT/'breakup.csv',index=False,mode='x')
    b=pd.DataFrame(bands)
    b.to_csv(OUT/'bands.csv',index=False,mode='x')
    print(s.query('cutoff==30 and rcs=="MEDIUM"').groupby(['period','cloud','model']).km.mean().unstack().round(2))
    print(b.pivot_table(index='model',columns='cloud',values='peak_km'))
if __name__=='__main__':run()
