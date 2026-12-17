"""Prefix-only speed and propagation summaries for H25."""
from unittest.mock import patch
import sys
import numpy as np
from research.h25_audit import (ROOT,OLD,H23,GROUPS,FOCUS,Path,load,read,verify,digest,seal,
    save_csv,log,h12,raw,directory,Satrec,predict,DAY,key,col)
from research.h22_history import nearest

SPEED=["speed_now","v50","v90","v10","vdisp","vchange","span","cadence"]
EXTRA=SPEED+[f"{k}{lag}" for lag in (7,14,30) for k in
        ("seconds","upper_sec","recent_sec","phase_km","coherence","radial_fraction")]
EXTRA+=["anchor"]


def phase(times,sats,states):
    # Inputs end at the forecast origin. All comparison endpoints are in this prefix.
    now=times[-1]
    idx=np.searchsorted(times,now-35*DAY)
    speed=np.array([np.linalg.norm(s[3:]) for s in states[idx:] if s is not None])
    if len(speed)==0 or states[-1] is None:
        raise ValueError("Missing current state")
    v10,v50,v90=np.quantile(speed,[.1,.5,.9])
    result=dict(speed_now=speed[-1],v50=v50,v90=v90,v10=v10,vdisp=(v90-v10)/v50,
                vchange=speed[-1]/v50,span=(now-times[idx])/DAY,cadence=np.median(np.diff(times[idx:]))/DAY)
    anchors=[]
    for lag,tolerance in ((7,1.5),(14,2),(30,3)):
        seen=set()
        seconds,sign,radial=[],[],[]
        for shift in (0,5,10,15,20,25,30,40,50,60,75):
            i=nearest(times,now-shift*DAY,2*DAY)
            if not i or i in seen or states[i] is None:
                continue
            seen.add(i)
            j=nearest(times[:i],times[i]-lag*DAY,tolerance*DAY)
            if j is None:
                continue
            f=predict(sats[j],sats[i])
            if f is None:
                continue
            delta=states[i][:3]-f[:3]
            v=f[3:]
            norm=np.linalg.norm(delta)
            seconds.append(norm/np.linalg.norm(v))
            sign.append(np.sign(delta@v))
            radial.append(abs(delta@f[:3])/(np.linalg.norm(f[:3])*max(norm,1e-9)))
        if seconds:
            center,high=np.quantile(seconds,[.5,.8])
            estimates=(center,high,seconds[0],center*v50,abs(np.mean(sign)),np.median(radial))
            anchors.append((lag,center*v50))
        else:
            estimates=[np.nan]*6
        for k,value in zip(("seconds","upper_sec","recent_sec","phase_km","coherence","radial_fraction"),estimates):
            result[k+str(lag)]=value
    # Smooth normalization, prioritizing the nearest available horizon.
    result["anchor"]=max(10.,anchors[-1][1]*(30/anchors[-1][0])**1.5) if anchors else 100.
    return result


def enrich(rows,tracks):
    byid={}
    for r in rows:
        byid.setdefault(r["id"],[]).append(r)
    for k,batch in byid.items():
        tr=tracks[k]
        times=np.array(sorted(tr))
        sats=[Satrec.twoline2rv(*tr[t][:2]) for t in times]
        states=[predict(s,s) for s in sats]
        for r in batch:
            t=float(r["origin"])
            i=np.searchsorted(times,t,side="right")
            assert i>=3 and times[i-1]==t
            r.update(phase(times[:i],sats[:i],states[:i]))
    return rows


def prepare(year):
    verify(ROOT/"inputs.json")
    dst=ROOT/str(year)
    dst.mkdir(exist_ok=True)
    for g in GROUPS:
        path=dst/(g+".csv")
        receipt=path.with_suffix(".json")
        if receipt.exists():
            verify(receipt)
            continue
        src=raw(year,g)
        f=directory(year)/str(year)/(g+".csv")
        verify(f.with_suffix(".json"))
        rows=load(f)
        with patch.object(h12,"OUT",src):
            tracks=h12.tracks(year)
        enrich(rows,tracks)
        save_csv(path,[dict(group=g,id=r["id"],day=r["day"],origin=r["origin"],
                          **{k:r[k] for k in EXTRA}) for r in rows])
        seal(receipt,{p.as_posix():digest(p) for p in (path,f,src/str(year)/"elements.csv")})
        log(f"H25c {year} {g} {len(rows)} speed histories cached.")


def data(year,g):
    p=ROOT/str(year)/(g+".csv")
    verify(p.with_suffix(".json"))
    rows=load(directory(year)/str(year)/(g+".csv"))
    for r,feat in zip(rows,load(p),strict=True):
        assert key(r)==key(feat) and r["origin"]==feat["origin"]
        r.update(feat)
    return rows


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in [[str(y)] for y in range(2022,2026)]:
        raise ValueError("Specify a historical year with assertions")
    prepare(int(sys.argv[1]))
