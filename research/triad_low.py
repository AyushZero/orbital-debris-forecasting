"""Additional near-decay windows and separate fragmentation groups."""
from research.triad_arcs import (ROOT as OLD,RAW,read,lock,Satrec,verify_checksum,ZipFile,
                                Counter,ProcessPoolExecutor,HORIZONS,bisect_left,csv,rank)
ROOT=OLD.parent/"triad-low-v1"
YEARS=(2025,2023,2021)
HOLD={"2000-055":"NOAA 16 DEB","2002-032":"NOAA 17 DEB","1995-015":"DMSP 5D-2 F13 DEB"}


def members():
    prior={r["id"]:r["split"] for path in OLD.glob("arcs-*.json") for r in read(path)}
    blocked=set(read(OLD.parent/"s22-v1/lock-v2/blocked.json"))
    archived=read(OLD.parent/"cartesian-v1/members.json")
    older=read(OLD.parent/"energy-v2/members.json")
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        cat=list(csv.DictReader(f))
    forbid={r["INTLDES"][:8] for r in cat if r["NORAD_CAT_ID"] in prior and prior[r["NORAD_CAT_ID"]]=="test"}
    forbid.update(("1982-092","1997-051","1993-036","2006-057","2019-006","2013-030","2024-140"))
    ids={}
    for r in cat:
        k,g=r["NORAD_CAT_ID"],r["INTLDES"][:8]
        if k in blocked or g in forbid or len(k)!=5 or r["OBJECT_TYPE"]!="DEBRIS":
            continue
        if g in HOLD:
            if r["SATNAME"]==HOLD[g]:
                assert k not in prior
                ids[k.encode()]=(g,"test")
        elif k in older and older[k][1] in ("train","validation"):
            ids[k.encode()]=(g,older[k][1])
        elif k in archived and archived[k][1]=="train" and prior.get(k,"train")=="train":
            ids[k.encode()]=(g,"train")
    return ids


def collect(year):
    if (ROOT/f"arcs-{year}.json").exists():
        return
    ids=members()
    tracks={k:{} for k in ids}
    yy=str(year)[2:].encode()
    with ZipFile(RAW/f"tle{year}.txt.zip") as z,z.open(z.namelist()[0]) as f:
        for a in f:
            if a[:2]!=b"1 " or a[2:7] not in ids or a[18:20]!=yy:
                continue
            b=next(f)
            if b[:7]!=b"2 "+a[2:7] or not (a[68:69].isdigit() and b[68:69].isdigit()):
                continue
            try:
                d=float(a[20:32])
                tr=tracks[a[2:7]]
                if d in tr or float(b[52:63])<11:
                    continue
                pair=[line[:69].decode() for line in (a,b)]
                verify_checksum(*pair)
                tr[d]=pair
            except ValueError:
                continue
    rows=[]
    labels={}
    for key,tr in tracks.items():
        k=key.decode()
        event,split=ids[key]
        times=sorted(tr)
        last=-100
        count=0
        for i,t in enumerate(times):
            if t-last<10:
                continue
            left=bisect_left(times,t-14)
            if i-left<2 or t-times[left]<7.001:
                continue
            sat=Satrec.twoline2rv(*tr[t])
            per=sat.radiusearthkm*(sat.a*(1-sat.ecco)-1)
            if not 155<=per<350 or sat.radiusearthkm*(sat.a*(1+sat.ecco)-1)>2050:
                continue
            uid=f"{year}-{k}-{count}"
            targets={}
            for h,tol in HORIZONS.items():
                m=bisect_left(times,t+h)
                u=min(times[m-1:m+1],key=lambda v:abs(v-t-h))
                if abs(u-t-h)<=tol:
                    targets[str(h)]=u
            rows.append(dict(uid=uid,id=k,year=year,event=event,split=split,per=per,
                             tle=[tr[v] for v in times[left:i+1]],day=t,targets=targets))
            labels[uid]={h:tr[u] for h,u in targets.items()}
            count+=1
            last=t
            if split=="test" or count>=3:
                break
    lock(ROOT/f"labels-{year}.json",labels)
    lock(ROOT/f"arcs-{year}.json",rows)
    print(year,Counter((r["split"],r["per"]<300) for r in rows),flush=True)


if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(collect,YEARS))

