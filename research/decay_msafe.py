"""D3 pre-issue weather sensitivity using archived monthly NASA MSAFE vintages."""
import argparse,calendar,hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd
import pymsis
from research.cloud_atmosphere import HEIGHTS
from research.decay_experiment import prepare,forecast
from research.decay_audit import FOLDS,H,metadata,cohorts,cache,counts,labels


def parse(raw):
    text=raw.decode('latin1').upper()
    if 'TABLE 3' not in text or 'F10.7' not in text or '50%' not in text:
        raise ValueError('Unexpected forecast table')
    months={m.upper():i for i,m in enumerate(calendar.month_abbr) if i}
    data={}
    for line in text.splitlines():
        f=line.split()
        if len(f)!=8 or f[1] not in months:continue
        key=f'{int(float(f[0]))}-{months[f[1]]:02}'
        if key in data:raise ValueError('Duplicate month')
        data[key]=float(f[3]),float(f[6])
    return data


def vintage(day):
    return str(np.datetime64(int(day),'D').astype('datetime64[M]')-np.timedelta64(1,'M'))


def profiles(days,values):
    t=days.astype('datetime64[D]')
    f,ap=np.array([values[str(m)] for m in t.astype('datetime64[M]')]).T
    if not ((f>0)&(ap>=0)&np.isfinite(f+ap)).all():raise ValueError('Invalid data')
    i,j,k,l=np.indices((len(days),len(HEIGHTS),4,4)).reshape(4,-1)
    rho=pymsis.calculate(t.astype('datetime64[s]')[i],90.*l,-67.5+45*k,HEIGHTS[j],
        f107s=f[i],f107as=f[i],aps=np.repeat(ap[i,None],7,axis=1),version=2.0)[:,0]
    log=np.log(rho.astype(float).reshape(len(days),len(HEIGHTS),-1).mean(-1))
    if not np.isfinite(log).all() or (np.diff(log,axis=1)>=0).any():
        raise ArithmeticError('Invalid MSAFE profiles')
    return log


def calendar_grid(source,origins):
    manifest=json.loads((source/'manifest.json').read_text())
    tags=np.array([vintage(t) for t in origins])
    loc=np.full(len(tags),-1,dtype=np.int64)
    grid=[]
    for tag in sorted(set(tags)):
        raw=(source/(tag+'.txt')).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==manifest[tag]['sha256']
        sel=tags==tag
        first=origins[sel].min()
        days=np.arange(first,origins[sel].max()+185)
        loc[sel]=sum(map(len,grid))+origins[sel]-first
        values=parse(raw)
        grid.append(profiles(days,values))
    assert (loc>=0).all()
    return loc,np.vstack(grid),tags


def run(source,out):
    out.mkdir(parents=True,exist_ok=False)
    c=cache()
    rows=cohorts(c)
    meta=metadata(rows,c)
    loc,log,tags=calendar_grid(source,np.floor(meta.origin).to_numpy(int))
    np.savez(out/'weather.npz',loc=loc,log=log,tags=tags)
    summary=[]
    for fold in FOLDS:
        ix=np.flatnonzero(c.family==fold)
        params=prepare(c,ix,fold)
        for h in H:
            q=labels(meta,c,rows,h).iloc[ix].copy()
            steps=2*(h+1)+int(fold=='cosmos1408' and h>30)
            q['vintage']=tags[ix]
            for mode,name in enumerate(('msafe','msafe_factor')):
                z=forecast(c.s.numpy()[ix],h+c.delta[ix],steps,loc[ix],c.f.numpy()[ix],log,
                           c.dynamic.cos.numpy(),*params,mode)
                q[name]=np.isfinite(z[:,0])
                q[name+'_hp']=z[:,1]
                for (panel,cloud),g in q.groupby(['panel','cloud']):
                    summary.append(dict(panel=panel,cloud=cloud,h=h,model=name,**counts(g,name)))
            q.to_csv(out/f'{fold}_{h}.csv',mode='x',index=False)
    df=pd.DataFrame(summary)
    df.to_csv(out/'counts.csv',index=False,mode='x')
    print(df[df.cloud=='cosmos1408'][['panel','model','h','missed','false_exit']].to_string(index=False))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    run(args.source,args.out)
