"""Retrospective RCS stratification. No epoch availability, diameter or causal interpretation."""
import csv,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import wasserstein_distance
from research.observed_breakup import OUT as BREAK,PARENTS,event

OUT=Path('results/radar-selection-v1')
LAUNCH=dict(fengyun='1999-025',cosmos1408='1982-092',iridium='1997-051',cosmos2251='1993-036')
CLASSES=['SMALL','MEDIUM']

def catalogue():
    ids=json.loads(Path('data/clean/index.json').read_text())
    if set(ids.values())!=set(PARENTS):raise ValueError('Only development IDs permitted')
    found={}
    with open('data/raw/space-track/satcat.csv',encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            k=r['NORAD_CAT_ID']
            if k not in ids:continue
            if k in found or r['OBJECT_TYPE']!='DEBRIS' or r['INTLDES'][:8]!=LAUNCH[ids[k]]:
                raise ValueError(('Identity',k))
            if r['RCSVALUE'] not in ('','0'):raise ValueError('Review numeric RCS source')
            found[k]=r['RCS_SIZE'] or 'UNKNOWN'
    if found.keys()!=ids.keys():raise ValueError('Missing IDs')
    return pd.DataFrame(dict(cloud=ids,rcs=found)).rename_axis('id').reset_index()

def weights(x,y):
    a=x.value_counts()
    b=y.value_counts(normalize=True)
    if not set(b.index)<=set(a.index):raise ValueError('No common support')
    return x.map(b/a).fillna(0).to_numpy(float)

def projected(x,y,w):
    angles=np.arange(12)*np.pi/12
    dirs=np.array([np.cos(angles),np.sin(angles)])
    return np.mean([wasserstein_distance(u,v,u_weights=w) for u,v in zip((x@dirs).T,(y@dirs).T)])

def compare(a,b):
    cols=['perigee','apogee']
    x=a[cols].values
    y=b[cols].values
    w=weights(a.rcs,b.rcs)
    return dict(n=len(a),later=len(b),ess=1/(w@w),small_early=(a.rcs=='SMALL').mean(),
        small_later=(b.rcs=='SMALL').mean(),raw=projected(x,y,None),adjusted=projected(x,y,w))

def run(out=OUT):
    out.mkdir(exist_ok=False)
    cat=catalogue()
    obs=pd.read_csv(BREAK/'observations.csv',dtype={'id':str})
    first=cat.merge(obs[obs.label=='first'],how='left',on=['id','cloud'],validate='one_to_one')
    if first.age.count()!=len(obs[obs.label=='first']):raise ValueError('Unmatched')
    for day in (30,60,120,150,210,300):
        first[str(day)]=first.id.isin(obs[obs.label==str(day)].id)
    first.to_csv(out/'members.csv',index=False)
    stats=[]; scores=[]; uncertainty=[]
    rng=np.random.default_rng(217)
    for g in PARENTS:
        f=first[first.cloud==g]
        for k,d in f.groupby('rcs'):
            stats.append(dict(cloud=g,rcs=k,indexed=len(d),seen=d.age.count(),median=d.age.median(),
                early=(d.age<=30).sum(),support120=d['120'].sum(),support300=d['300'].sum(),
                bstar=d.bstar.median(),iqr=d.a.quantile(.75)-d.a.quantile(.25)))
        f=f[f.rcs.isin(CLASSES)&f.age.notna()]
        for cut in (30,60,120):
            early=f[f.age<=cut]
            late=f[f.age>cut]
            for k in ['all',*CLASSES]:
                a=early if k=='all' else early[early.rcs==k]
                b=late if k=='all' else late[late.rcs==k]
                if min(len(a),len(b))==0:continue
                scores.append(dict(cloud=g,family=event(g),cut=cut,rcs=k,**compare(a,b)))
            if cut==30:
                # Sampling variation conditional on this event, never independent event replications.
                for _ in range(200):
                    a=early.iloc[rng.integers(len(early),size=len(early))]
                    b=late.iloc[rng.integers(len(late),size=len(late))]
                    if set(a.rcs)!=set(CLASSES):continue
                    uncertainty.append(dict(cloud=g,**compare(a,b)))
    for name,rows in [('summary',stats),('scores',scores),('bootstrap',uncertainty)]:
        pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False)
    print(pd.DataFrame(stats).round(3).to_string(index=False))
    print(pd.DataFrame(scores).query('rcs=="all"').round(3).to_string(index=False))
if __name__=='__main__':run()
