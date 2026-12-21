"""Orbit-averaged perturbations at issue. SI time, km distances, mean equator of date."""
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
import json, csv, calendar
import numpy as np
from research.raw_orbit import R,MU,elements

ROOT=Path("results/unified-v1")
RAW=Path("data/raw")
DAY=86400


@lru_cache(None)
def weather():
    gfz={}
    for line in (RAW/"gfz-energy-v2.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        z=line.split()
        k=int(datetime(*map(int,z[:3]),tzinfo=timezone.utc).timestamp()//DAY)
        vals=[float(z[25]),*map(float,z[15:23])]
        gfz[k]=[x if x>=0 else gfz.get(k-1,vals)[i] for i,x in enumerate(vals)]
    return gfz,json.loads(Path("results/delft-v1/density.json").read_text())


@lru_cache(None)
def dst(year):
    path=RAW/"omni"/f"kyoto{year}.csv"
    values=[]
    with path.open() as f:
        for row in csv.reader(f):
            dt=datetime.fromisoformat(row[0])
            assert dt.year==year and (dt.timetuple().tm_yday-1)*24+dt.hour==len(values)
            v=float(row[1])
            values.append(v if abs(v)<999 else (values[-1] if values else 0))
    if len(values)!=24*(365+calendar.isleap(year)):
        raise ValueError(f"Incomplete Kyoto data for {year}")
    return np.array(values)


def drivers(pair):
    year=2000+int(pair[0][18:20])
    offset=(float(pair[0][20:32])-1)*24
    hour=int(offset)
    if hour<24:
        raise ValueError("Need prior day of weather")
    w=dst(year)[hour-24:hour]
    epoch=datetime(year,1,1,tzinfo=timezone.utc).timestamp()+offset*3600
    b=int(epoch//10800)
    data,coef=weather()
    ap=np.log1p([data[k//8][1+k%8] for k in range(b-1,b-17,-1)])
    flux=data[b//8-1][0]/100
    x=[1,flux,ap[0],ap[:3].mean(),ap[:8].mean(),ap[8:].mean(),ap[:8].max(),
       ap[0]-ap[1],flux*(ap[0]-ap[:8].mean())]
    return epoch,[*x[1:],np.clip(np.dot(x,coef),-.7,.7),w[-1]/50,w.min()/50,(w[-1]-w[-7])/50]


@lru_cache(None)
def zonals():
    out={}
    with (RAW/"EGM96.gfc").open() as f:
        for line in f:
            s=line.split()
            if s and s[0]=="gfc" and int(s[2])==0:
                l=int(s[1])
                if 3<=l<=8:
                    out[l]=-np.sqrt(2*l+1)*float(s[3])
                if l>=8:
                    break
    assert len(out)==6
    return out


def bodies(times):
    import erfa
    from astropy.time import Time
    from astropy.coordinates import get_body_barycentric
    t=Time(times,format="unix").tt
    rot=erfa.pmat06(t.jd1,t.jd2)
    earth=get_body_barycentric("earth",t)
    return [(rot@(get_body_barycentric(name,t)-earth).xyz.to_value("km").T[:,:,None]).squeeze(-1)
            for name in ("sun","moon")]


def moments(states,epochs):
    """Gauss rates averaged in eccentric anomaly. External field held at origin."""
    i,O,e,w,M,n,c,a,d=np.asarray(states).T[:,:,None]
    E=(np.arange(48)+.5)*np.pi/24
    g=1-e*np.cos(E)
    r=a*g
    cosf=(np.cos(E)-e)/g
    sinf=np.sqrt(1-e**2)*np.sin(E)/g
    x=cosf*np.cos(w)-sinf*np.sin(w)
    y=sinf*np.cos(w)+cosf*np.sin(w)
    normal=np.stack([np.sin(O)*np.sin(i),-np.cos(O)*np.sin(i),np.cos(i)],2)
    node=np.stack([np.cos(O),np.sin(O),0*i],2)
    radial=node*x[:,:,None]+np.cross(normal,node)*y[:,:,None]
    tang=np.cross(normal,radial)
    p=a*(1-e*e)
    h=np.sqrt(MU*p)
    z=radial[:,:,2]
    prev,cur,dp,dc=1,z,0,1
    A,B,C=0,0,0
    coeff=zonals()
    for l in range(2,9):
        prev,cur=cur,((2*l-1)*z*cur-(l-1)*prev)/l
        dp,dc=dc,((2*l-1)*(prev+z*dc)-(l-1)*dp)/l
        if l>=3:
            s=coeff[l]*MU/r**2*(R/r)**l
            A+=s*(l+1)*cur
            B-=s*dc*tang[:,:,2]
            C-=s*dc*normal[:,:,2]
    pos=radial*r[:,:,None]
    def dot(u,v):
        return (u*v).sum(-1)
    for body,mu in zip(bodies(epochs),(1.32712440018e11,4902.8)):
        b=body[:,None,:]
        delta=b-pos
        acc=mu*(delta/np.linalg.norm(delta,axis=2,keepdims=True)**3-b/np.linalg.norm(b,axis=2,keepdims=True)**3)
        if mu>1e10:
            # Nominal 0.01 m²/kg, cylindrical shadow. SRP does not use fitted B* as area.
            unit=b/np.linalg.norm(b,axis=2,keepdims=True)
            along=dot(unit,pos)
            lit=(along>=0)|(r*r-along*along>R**2)
            acc-=unit*(4.56e-9*1.3*.01*lit*(149597870.7/np.linalg.norm(b,axis=2))**2)[:,:,None]
        A+=dot(radial,acc)
        B+=dot(tang,acc)
        C+=dot(normal,acc)
    avg=lambda v: (g*v).mean(1)*DAY
    inc=avg(r*x*C/h)
    node_rate=avg(r*y*C/h/np.maximum(np.sin(i),1e-5))
    de=avg((p*sinf*A+((p+r)*cosf+r*e)*B)/h)
    edw=avg((-p*cosf*A+(p+r)*sinf*B)/h)-e[:,0]*np.cos(i[:,0])*node_rate
    # Normalize co-rotating drag to the observed rate of energy loss.
    vr=MU/h*e*sinf
    vt=h/r
    rel=vt-7.292115e-5*r*np.cos(i)
    dens=np.exp(-(r-a*(1-e))/50)
    q=dens*np.hypot(vr,rel)
    power=avg(q*(vr**2+vt*rel))
    eccentric=-avg((-p*sinf*vr-((p+r)*cosf+r*e)*rel)*q/h)*MU/(2*a[:,0]*power)
    return np.column_stack([inc,node_rate,de,edw,eccentric.clip(0,1)])
