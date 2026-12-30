"""Laser pass inventory and station motion in TEME. No forecast evaluation here."""
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
import gzip
import numpy as np
import pandas as pd
from astropy.coordinates import ITRS,TEME,CartesianRepresentation
from astropy.time import Time
from astropy.utils import iers
import astropy.units as u
from research.passive_fetch import RAW,IDS

DAY=86400
C=299792.458
OUT=Path('results/passive-observations-v1')


def seconds(midnight,start,t):
    if not 0<=t<2*DAY:
        raise ValueError('Invalid seconds')
    return midnight+t+(DAY if t<start-43200 else 0)


def points(combined=False,require_delay=True):
    for file in sorted(RAW.glob('*.np*')):
        if not combined and file.suffix=='.np2' and not file.name.startswith('envisat'):
            continue
        for line in file.read_text().splitlines():
            f=line.split()
            if not f:
                continue
            tag=f[0].upper()
            if tag=='H2':
                site=f[2]
            elif tag=='H3':
                key=f[4].zfill(5)
                assert file.name.startswith(IDS[key]+'_')
            elif tag=='H4':
                assert f[1]=='1' and f[-2]=='2' and f[15:17]==['0','0']
                delay_applied=f[18]=='1'
                day=datetime(*map(int,f[2:5]),tzinfo=timezone.utc).timestamp()
                start=int(f[5])*3600+int(f[6])*60+int(f[7])
                end=datetime(*map(int,f[8:14]),tzinfo=timezone.utc).timestamp()
            elif tag=='11':
                assert f[4]=='2'
                if require_delay and not delay_applied:
                    continue
                t=seconds(day,start,float(f[1]))
                tof=float(f[2])
                if not day+start-90<=t<=end+90 or not 0<tof<.1:
                    raise ValueError((file,t-day,start,end-day,tof))
                yield key,site,t,tof


def sessions(group):
    group=group.sort_values('tx')
    for _,part in group.groupby((group.tx.diff()>900).cumsum()):
        yield part.iloc[len(part)//2]


def stations():
    catalog=defaultdict(list)
    for file in RAW.glob('*.snx.gz'):
        epoch=datetime.strptime(file.name.split('.')[2],'%y%m%d').replace(tzinfo=timezone.utc).timestamp()-2.5*DAY
        values=defaultdict(dict)
        for line in gzip.open(file,'rt'):
            f=line.split()
            if len(f)>9 and f[1] in ('STAX','STAY','STAZ'):
                assert f[6]=='m'
                values[f[2]][f[1][-1]]=float(f[8])
        for name,v in values.items():
            xyz=np.array([v[c] for c in 'XYZ'])
            assert 6300000<np.linalg.norm(xyz)<6500000
            catalog[name].append((epoch,xyz))
    return catalog


def site(xyz,t):
    time=Time(t,format='unix',scale='utc')
    with iers.conf.set_temp('auto_download',False):
        return ITRS(CartesianRepresentation(xyz.T*u.m),obstime=time).transform_to(
            TEME(obstime=time)).cartesian.xyz.to_value(u.km).T


def run(out,combined=False,require_delay=True):
    data=pd.DataFrame(points(combined,require_delay),columns=['key','site','tx','tof'])
    print('raw',len(data),'duplicates',data.duplicated().sum())
    data=data.drop_duplicates()
    conflicts=data.duplicated(['key','site','tx'],keep=False)
    print('conflicting',sum(conflicts))
    passes=pd.DataFrame([r for _,g in data[~conflicts].groupby(['key','site']) for r in sessions(g)])
    passes=passes.sort_values(['key','tx','site']).reset_index(drop=True)
    cat=stations()
    clock=[]
    coords=[]
    for r in passes.itertuples():
        t,x=min(cat[r.site],key=lambda a:abs(a[0]-r.tx),default=(np.inf,np.full(3,np.nan)))
        clock.append(abs(t-r.tx)/DAY)
        coords.append(x)
    passes['site_age']=clock
    passes['usable']=passes.site_age<=14
    print(passes.groupby('key').usable.agg(['size','sum']))
    out.mkdir(exist_ok=False)
    passes.to_csv(out/'passes.csv',index=False)
    x=passes[passes.usable]
    xyz=np.stack(coords)[passes.usable]
    tx=x.tx.to_numpy()
    tof=x.tof.to_numpy()
    np.savez(out/'geometry.npz',tx=site(xyz,tx),rx=site(xyz,tx+tof),range_km=C*tof/2,
             bounce=tx+tof/2,xyz=xyz)


if __name__=='__main__':
    run(OUT)
