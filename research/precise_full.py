"""Post hoc all-day extension. Score every pair-window without proximity selection."""
from itertools import combinations
from zipfile import ZipFile
from pathlib import Path
import pandas as pd
import numpy as np
from research.precise_predict import catalogue,center,history,learned,sgp,torch,IDS,DAYS
from research.precise_reference import RAW,name,vector,SAT
from research.precise_score import minimum

OFF=np.r_[np.arange(-3600,3600,60),3590]
DETAIL=np.arange(-3600,3600,10)


def full(day,sat):
    file=name(day,sat,'COM')
    with ZipFile(RAW/file) as z:
        lines=z.read(file[:-3]+'sp3').splitlines()
    out=[]
    for i,line in enumerate(lines):
        if line.startswith(b'*'):
            stamp=line.split()
            h,m,s=map(float,stamp[-3:])
            assert h*3600+m*60+s==len(out)*10
            assert lines[i+1][:4]==('P'+SAT[sat]).encode()
            out.append(vector(lines[i+1])+vector(lines[i+2]))
    y=np.array(out)
    assert y.shape==(8640,6) and np.isfinite(y).all()
    y[:,3:]*=1e-4
    return y.reshape(12,720,6)


def run(out,days=DAYS,leads=(12,24)):
    torch.set_num_threads(1)
    out.mkdir(exist_ok=False)
    gp=catalogue()
    rows=[]
    loc={}
    for day in days:
        for j in range(12):
            clock=center(day)+(2*j-11)*3600
            for lead in leads:
                for k,sat in IDS.items():
                    if sat=='S1A':
                        continue
                    p=history(gp[k],clock-lead*3600)
                    if p:
                        loc[day,j,lead,sat]=len(rows)
                        rows.append(dict(**p,id=k,clock=clock))
    models=dict(learned(rows,np.array([r['clock'] for r in rows]),OFF))
    models['sgp4']=np.array([sgp([r['history'][-1]],r['clock']+OFF)[:,0] for r in rows])
    assert all(np.isfinite(x).all() for x in models.values())
    np.savez(out/'models.npz',**models)
    pd.DataFrame([(*k,v) for k,v in loc.items()],columns=['date','window','lead_h','sat','index']).to_csv(out/'ids.csv',index=False)
    table=[]
    for day in days:
        data={s:full(day,s) for s in SAT}
        for j in range(12):
            for a,b in combinations('ABC',2):
                y=np.stack([data[k][j] for k in (a,b)],axis=1)
                actual=minimum(y,DETAIL)
                coarse=minimum(y[(OFF+3600)//10],OFF)
                record=dict(date=day,window=j,pair=a+b,km=actual['km'],t=actual['t'],edge=actual['edge'],
                            check=abs(coarse['km']-actual['km']))
                for lead in leads:
                    keys=[(day,j,lead,s) for s in (a,b)]
                    if not all(k in loc for k in keys):
                        continue
                    ids=[loc[k] for k in keys]
                    for m,x in models.items():
                        fit=minimum(x[ids].transpose(1,0,2),OFF)
                        record[f'{m}_{lead}']=fit['km']
                        record[f'{m}_{lead}_t']=fit['t']
                table.append(record)
    df=pd.DataFrame(table)
    df.to_csv(out/'pairs.csv',index=False)
    print(len(rows),len(df),df.check.max(),df.groupby('pair').km.min())
    for r in (5,25):
        print('positive windows',r,len(df[df.km<=r]))
        for m in models:
            for lead in leads:
                v=df[f'{m}_{lead}']
                print(m,lead,v.count(),sum((df.km<=r)&v.notna()),sum(v<=r),sum((v<=r)&(df.km<=r)))


if __name__=='__main__':
    import sys
    if '--selected' in sys.argv:
        from research.precise_extra import selected
        run(Path('results/precise-selected-v1'),selected(),(12,24,72,168))
    else:
        run(Path('results/precise-full-v1'))
