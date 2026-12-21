"""One central normal point per Envisat pass. Raw two-way range check in km."""
from pathlib import Path
from datetime import datetime,timezone
import gzip
from astropy.coordinates import ITRS,GCRS,CartesianRepresentation
from astropy.time import Time
from astropy import units as u
from research.transfer_issue import ROOT,torch,np,augment,position,read,lock,digest
from research.orbit_transfer import observed,Satrec,transform,reference
from research.arc_axis import aligned,DAY
from research.transfer_fit import features,weather

EDC=Path("data/raw/edc")


def passes():
    sessions=[]
    for file in sorted(EDC.glob("envisat_2021*.npt")):
        for line in file.read_text().splitlines():
            fields=line.split()
            if not fields:
                continue
            if fields[0]=="H2":
                station=fields[2]
            if fields[0]=="H3":
                assert int(fields[4])==27386
            if fields[0]=="H4":
                assert fields[-2]=="2"
                midnight=datetime(*map(int,fields[2:5]),tzinfo=timezone.utc).timestamp()
                sessions.append([])
            if fields[0]=="11":
                assert fields[4]=="2"
                sessions[-1].append((station,midnight+float(fields[1]),float(fields[2])))
    return [s[len(s)//2] for s in sessions]


def stations():
    result={}
    for line in gzip.open(EDC/"ilrsa.snx.gz","rt"):
        f=line.split()
        if len(f)>9 and f[1] in ("STAX","STAY","STAZ"):
            result.setdefault(f[2],{})[f[1][-1]]=float(f[8])
    return {k:np.array([v[c] for c in "XYZ"]) for k,v in result.items()}


def site(x,t):
    tm=Time(t,format="unix",scale="utc")
    return ITRS(CartesianRepresentation(x*u.m),obstime=tm).transform_to(
        GCRS(obstime=tm)).cartesian.xyz.to_value(u.km)


def run():
    torch.set_num_threads(1)
    coords=stations()
    sats=[Satrec.twoline2rv(*s) for s in read(ROOT/"envisat.json")]
    tracks={observed(s)[0]:s for s in sats}
    preds=[]
    sessions=passes()
    for i,(station,tx,tof) in enumerate(sessions):
        bounce=tx+tof/2
        for h,tol in ((7,.5),(30,1)):
            cutoff=tx-h*DAY
            times=sorted(t for t in tracks if cutoff-14*DAY<=t<=cutoff)
            if len(times)<3 or times[-1]-times[0]<7*DAY or bounce-times[-1]>(h+tol)*DAY:
                continue
            x=transform([observed(tracks[t]) for t in times])[:,:7]
            d=(bounce-times[-1])/DAY
            hist,[(p,uvec)]=aligned(x,[d])
            raw=dict(**hist,p=p,u=uvec,days=d)
            row=augment(raw)
            y,code=reference(tracks[times[-1]],bounce)
            assert not code
            preds.append(dict(i=i,h=h,origin=times[-1],station=station,tx=tx,
                sgp4=y[:3].tolist(),tail=position(features(raw,weather()),"tail"),new=position(row,"solar-model")))
    lock(ROOT/"solar-slr-predictions.json",preds)
    errors=[]
    for r in preds:
        k,t,tof=sessions[r["i"]]
        a,b=site(coords[k],t),site(coords[k],t+tof)
        distances={m:abs((np.linalg.norm(a-r[m])+np.linalg.norm(b-r[m]))/2-299792.458*tof/2)
                   for m in ("sgp4","tail","new")}
        errors.append(dict(i=r["i"],h=r["h"],station=k,**distances))
    lock(ROOT/"solar-slr-errors.json",errors)
    print("passes",len(sessions))
    for h in (7,30):
        x,y,z=[np.array([r[k] for r in errors if r["h"]==h]) for k in ("new","tail","sgp4")]
        print(h,len(x),np.round([np.median(x),np.median(y),np.median(z),x.mean(),z.mean(),sum(x<z)],3))


if __name__=="__main__":
    run()
