"""Independent laser-based orbit estimates. Check local interpolation against raw passes."""
from pathlib import Path
import gzip
from datetime import datetime,timezone
import numpy as np
import pandas as pd
from research.passive_observations import RAW,OUT,site,IDS

DEST=Path('results/passive-reference-v1')
CODES={'starlette':'L55','stella':'L56','larets':'L59'}


def orbit(path):
    lines=gzip.open(path,'rt').read().splitlines()
    sat=path.name.split('.')[2]
    assert 'ECF' in lines[0] and 'UTC' in lines[12] and 'FIT' in lines[0]
    code=CODES[sat]
    p=[]
    for i,line in enumerate(lines):
        if line.startswith('*'):
            f=line.split()
            t=datetime(*map(int,f[1:6]),tzinfo=timezone.utc).timestamp()+float(f[6])
            assert lines[i+1].startswith('P'+code) and lines[i+2].startswith('V'+code)
            p.append([t,*[float(lines[i+1][j:j+14]) for j in (4,18,32)]])
    x=np.array(p)
    assert len(x)==int(lines[0].split()[6]) and np.all(np.diff(x[:,0])==180)
    assert np.all((np.linalg.norm(x[:,1:],axis=1)>6400)&(np.linalg.norm(x[:,1:],axis=1)<8200))
    return x


def interpolate(x,epoch,width=12):
    j=int(np.searchsorted(x[:,0],epoch))
    a=j-width//2
    if a<0 or a+width>len(x):
        raise ValueError('Insufficient interpolation support')
    grid=x[a:a+width]
    t=grid[:,0]
    den=t[:,None]-t
    mask=np.eye(width,dtype=bool)
    den[mask]=1
    q=(epoch-t)/den
    q[mask]=1
    return q.prod(1)@grid[:,1:]


def run(out,source=OUT):
    obs=pd.read_csv(source/'passes.csv',dtype={'key':str,'site':str})
    obs=obs[obs.usable].reset_index(drop=True)
    with np.load(source/'geometry.npz') as g:
        clock=g['bounce']
        mid=(g['tx']+g['rx'])/2
        ranges=g['range_km']
    checks=[]
    rows=[]
    for path in sorted(RAW.glob('*.sp3.gz')):
        x=orbit(path)
        sat=path.name.split('.')[2]
        key=next(k for k,v in IDS.items() if v==sat)
        t,*p=x[len(x)//2]
        rows.append(dict(key=key,sat=sat,source=path.name,t=t,x=p[0],y=p[1],z=p[2]))
        for i in np.flatnonzero((obs.key==key)&(clock>x[6,0])&(clock<x[-7,0])):
            pos=interpolate(x,clock[i])
            checks.append(dict(i=i,sat=sat,source=path.name,t=clock[i],x=pos[0],y=pos[1],z=pos[2],
                change_m=np.linalg.norm(pos-interpolate(x,clock[i],10))*1000))
    out.mkdir(exist_ok=False)
    for records,name in [(rows,'centers'),(checks,'checks')]:
        df=pd.DataFrame(records)
        xyz=site(df[['x','y','z']].to_numpy()*1000,df.t.to_numpy())
        df[['px','py','pz']]=xyz
        if name=='checks':
            df['residual_m']=(np.linalg.norm(xyz-mid[df.i],axis=1)-ranges[df.i])*1000
            print(df.groupby('sat')[['change_m','residual_m']].agg(['size','median','min','max']).round(3).to_string())
        else:
            print(df.groupby('sat').size())
        df.to_csv(out/(name+'.csv'),index=False)


if __name__=='__main__':
    run(DEST)
