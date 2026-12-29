"""Read ESA Swarm SP3 and Sentinel-1A EOF into TEME, in km and seconds."""
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from astropy.time import Time
from astropy.coordinates import ITRS,TEME,CartesianRepresentation,CartesianDifferential
from astropy.utils import iers
import astropy.units as u
from research.precise_fetch import RAW,name,DAYS
from research.precise_predict import sentinel,center

T=np.arange(-3600,3601,10)
SAT={'A':'L47','B':'L48','C':'L49'}


def vector(line):
    return [float(line[i:i+14]) for i in (4,18,32)]


def sp3(day,sat,kind):
    file=name(day,sat,kind)
    with ZipFile(RAW/file) as z:
        hdr=ET.fromstring(z.read(file[:-3]+'HDR'))
        assert hdr.findtext('.//File_Name')==file[:-4]
        assert hdr.findtext('.//Validity_Start')=='UTC='+str(np.datetime64(int(center(day)-43200),'s'))
        text=z.read(file[:-3]+'sp3')
    assert b'IGS20' in text[:100] and b' GPS ' in text[:2000]
    start=text.index(b'*  '+day.strftime('%Y %m %d').encode()+b' 10 59')
    lines=text[start:].splitlines()
    out=np.full((len(T),6 if kind=='COM' else 3),np.nan)
    prefix=('P'+SAT[sat]).encode()
    for i,line in enumerate(lines):
        if not line.startswith(b'*'):
            continue
        hour,minute,sec=line[14:].split()[:3]
        seconds=(int(hour)-12)*3600+int(minute)*60+float(sec)
        if seconds>3601:
            break
        j=round((seconds+3600)/10)
        if not 0<=j<len(T) or abs(seconds-T[j])>.00001:
            continue
        assert lines[i+1].startswith(prefix)
        out[j,:3]=vector(lines[i+1])
        if kind=='COM':
            assert lines[i+2].startswith(b'V'+prefix[1:])
            out[j,3:]=np.array(vector(lines[i+2]))*1e-4
    return out


def eof(day,file):
    root=ET.parse(file)
    assert root.findtext('.//Ref_Frame')=='EARTH_FIXED'
    records={}
    for node in root.iter('OSV'):
        epoch=float(np.datetime64(node.findtext('UTC')[4:],'us').astype(int))/1e6
        if abs(epoch-center(day))<=3600:
            assert node.findtext('Quality')=='NOMINAL'
            records[epoch]=[float(node.findtext(c))/1000 for c in ('X','Y','Z','VX','VY','VZ')]
    return np.array([records[center(day)+k] for k in T])


def transform(y,clock):
    time=Time(clock,scale='utc',format='unix')
    np.testing.assert_allclose(time.gps%86400,43200+T,atol=1e-5,rtol=0)
    rep=CartesianRepresentation(y[:,:3].T*u.km,differentials=CartesianDifferential(y[:,3:].T*u.km/u.s))
    with iers.conf.set_temp('auto_download',False):
        fixed=ITRS(rep,obstime=time)
        inertial=fixed.transform_to(TEME(obstime=time))
        back=inertial.transform_to(ITRS(obstime=time))
    np.testing.assert_allclose(back.cartesian.xyz.to_value(u.km).T,y[:,:3],rtol=0,atol=1e-8)
    return np.column_stack([inertial.cartesian.xyz.to_value(u.km).T,inertial.velocity.d_xyz.to_value(u.km/u.s).T])


def run(out):
    out.mkdir(exist_ok=False)
    qc=[]
    ref={}
    for day,sat,file in ([(d,s,None) for d in DAYS for s in SAT]+[(d,'S1A',f) for d,f in sentinel().items()]):
        y=eof(day,file) if file else sp3(day,sat,'COM')
        assert np.isfinite(y).all() and np.all((np.linalg.norm(y[:,:3],axis=1)>6400)&(np.linalg.norm(y[:,:3],axis=1)<7400))
        vel=(y[:-4,:3]-8*y[1:-3,:3]+8*y[3:-1,:3]-y[4:,:3])/120
        dv=np.linalg.norm(vel-y[2:-2,3:],axis=1)*1000
        rec=dict(day=str(day),sat=sat,velocity_max_ms=dv.max())
        if not file:
            kin=sp3(day,sat,'KIN')
            delta=np.linalg.norm(y[:,:3]-kin,axis=1)*1000
            rec.update(matches=int(np.isfinite(delta).sum()),median_m=np.nanmedian(delta),
                       p95_m=np.nanpercentile(delta,95),max_m=np.nanmax(delta))
        qc.append(rec)
        ref[f'{sat}_{day}']=transform(y,center(day)+T)
        if len(qc)%15==0:
            print(len(qc),flush=True)
    np.savez(out/'reference.npz',**ref)
    pd.DataFrame(qc).to_csv(out/'qc.csv',index=False)
    print(pd.DataFrame(qc).describe().to_string())


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,required=True)
    run(cli.parse_args().out)
