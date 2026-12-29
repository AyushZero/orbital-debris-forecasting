"""Cross-check inter-window gaps, KIN records near passes and selection errors."""
from datetime import date
from itertools import combinations
from zipfile import ZipFile
import numpy as np
import pandas as pd
from orbital_lab.conjunction import interpolate,refine
from research.precise_reference import name,RAW,SAT,vector,DAYS
from research.precise_full import full
from research.precise_extra import selected
from pathlib import Path


def kin(day,sat,targets):
    file=name(day,sat,'KIN')
    with ZipFile(RAW/file) as z:
        data=z.read(file[:-3]+'sp3')
    assert b'IGS20' in data[:100] and b' GPS ' in data[:2000]
    lines=data.splitlines()
    result={}
    for i,line in enumerate(lines):
        if not line.startswith(b'*'):
            continue
        h,m,s=line[14:].split()[:3]
        sec=int(h)*3600+int(m)*60+float(s)
        if line[3:13]!=day.strftime('%Y %m %d').encode():
            sec-=86400
        if round(sec) in targets:
            assert lines[i+1][:4]==('P'+SAT[sat]).encode()
            result[round(sec)]=np.array(vector(lines[i+1]))
    return result


def run(out):
    out.mkdir(exist_ok=False)
    checks=[]
    gaps=[]
    refs=[]
    scan=pd.read_csv('results/precise-search-v1.csv')
    for day in DAYS+selected():
        xyz={s:full(day,s).reshape(-1,6) for s in SAT}
        for a,b in combinations('ABC',2):
            rel=xyz[a]-xyz[b]
            for k in range(720,8640,720):
                gaps.append(dict(date=day,pair=a+b,k=k,km=refine(rel[k-1],rel[k],10)[0]))
        if day not in selected():
            continue
        passes=pd.read_csv('results/precise-selected-v1/pairs.csv')
        passes=passes[(passes.date==str(day))&(passes.km<=25)]
        targets={int(round(r.window*7200+r.t)) for r in passes.itertuples()}
        wanted={v+j for v in targets for j in range(-5,6)}
        other={s:kin(day,s,wanted) for s in SAT}
        for r in passes.itertuples():
            a,b=r.pair
            t=r.window*7200+r.t
            common=set(other[a])&set(other[b])
            sec=min(common,key=lambda q:abs(q-t)) if common else None
            delta=np.nan
            if sec is not None and abs(sec-t)<=5:
                k,u=divmod(sec,10)
                rel=xyz[a]-xyz[b]
                v=interpolate(rel[k],rel[k+1],10,u/10)[:3]
                delta=np.linalg.norm(other[a][sec]-other[b][sec]-v)*1000
            checks.append(dict(day=day,pair=r.pair,t=t,sec=sec,difference_m=delta))
        for r in scan[(scan.date==str(day))&(scan.km<=30)].itertuples():
            a,b=r.pair
            rel=xyz[a]-xyz[b]
            k,u=divmod(r.block*21600+r.t,10)
            k=int(k)
            assert k+1<len(rel)
            distance=np.linalg.norm(interpolate(rel[k],rel[k+1],10,u/10)[:3])
            refs.append(dict(day=day,pair=r.pair,block=r.block,gp=r.km,actual_at_gp_t=distance))
    for label,items in [('gaps',gaps),('kin',checks),('scan',refs)]:
        pd.DataFrame(items).to_csv(out/(label+'.csv'),index=False)
    print('smallest gap',min(r['km'] for r in gaps))
    print(pd.DataFrame(checks).difference_m.describe())
    print(pd.DataFrame(refs).nsmallest(3,'gp'))


if __name__=='__main__':
    run(Path('results/precise-check-v1'))
