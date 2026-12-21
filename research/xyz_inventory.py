"""Pick whole new launches with no prior membership, and harvest low perigee windows."""
import csv, re, hashlib, sys
from collections import Counter
from research.dynamic_data import RAW,ROOT as OLD,FULL,Path,ZipFile,verify_checksum,Satrec,sat_epoch_datetime,DAY,read,lock
from bisect import bisect_left
ROOT=OLD.parent/"cartesian-v1"


def rank(k):
    return int(hashlib.sha256(("motion-v1/"+k).encode()).hexdigest(),16)


PRIOR=ROOT
ROOT=OLD.parent/"xyz-v1"


def members():
    ROOT.mkdir(exist_ok=True)
    used={r["cloud"] for name in ("inputs-2021","inputs-2023","inputs-2025","high-inputs")
          for r in read(PRIOR/(name+".json"))}
    return {k:(g,s) for k,(g,s) in read(PRIOR/"members.json").items() if g not in used}


def scan(year,ids=None,folder=ROOT,all_altitudes=False):
    if ids is None:
        ids=members()
    tracks={k.encode():{} for k in ids }
    yy=str(year)[2:].encode()
    with ZipFile(RAW/f"tle{year}.txt.zip") as z,z.open(z.namelist()[0]) as f:
        for a in f:
            if a[:2]!=b"1 " or a[2:7] not in tracks or a[18:20]!=yy:
                continue
            k=a[2:7]
            b=next(f)
            if b[:7]!=b"2 "+k or not (a[68:69].isdigit() and b[68:69].isdigit()):
                continue
            try:
                day=float(a[20:32])
                if day in tracks[k]:
                    continue
                n=float(b[52:63])*6.283185307179586/DAY
                axis=(398600.8/n**2)**(1/3)
                if axis>9000:
                    continue
                lines=[s[:69].decode() for s in (a,b)]
                verify_checksum(*lines)
                tracks[k][day]=lines
            except (ValueError,ZeroDivisionError):
                continue
    rows=[]
    labels={}
    for key,data in tracks.items():
        k=key.decode()
        g,split=ids[k]
        times=sorted(data)
        if len(times)<4:
            continue
        highs=[]
        for i,d in enumerate(times):
            left=bisect_left(times,d-14)
            if i-left<2 or d-times[left]<7:
                continue
            b=data[d][1]
            a=(398600.8/(float(b[52:63])*6.283185307179586/DAY)**2)**(1/3)
            e=float(b[26:33])*1.e-7
            per=a*(1-e)-6378.135
            if per<150 or a*(1+e)-6378.135>2090:
                continue
            if per>=445:
                if all_altitudes or split=="external":
                    highs.append((i,left))
                continue

            chosen=(i,left)
            break
        else:
            if not highs:
                continue
            chosen=highs[rank(k)%len(highs)]
        i,left=chosen
        d=times[i]
        sat=Satrec.twoline2rv(*data[d])
        origin=sat_epoch_datetime(sat).timestamp()
        per=sat.radiusearthkm*(sat.a*(1-sat.ecco)-1)
        epochs={}
        pairs={}
        for h,tol in ((7,.5),(30,1)):
            match=min(times,key=lambda a:abs(a-d-h))
            if abs(match-d-h)<=tol:
                pairs[str(h)]=data[match]
                epochs[str(h)]=sat_epoch_datetime(Satrec.twoline2rv(*data[match])).timestamp()
        if not epochs:
            continue
        rows.append(dict(id=k,cloud=g,split=split,origin=origin,per=per,year=year,
                         tle=[data[a] for a in times[left:i+1]],epochs=epochs))
        labels[k]=pairs
    print(year,Counter((r["split"],r["per"]<445,h) for r in rows for h in r["epochs"]),flush=True)
    lock(folder/f"inputs-{year}.json",rows)
    lock(folder/f"labels-{year}.json",labels)


if __name__=="__main__":
    members()
    for year in map(int,sys.argv[1:]):
        if not (ROOT/f"labels-{year}.json").exists():
            scan(year)
