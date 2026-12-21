"""New event panel and distinct low-perigee training windows."""
from research.triad_arcs import (RAW,read,lock,Path,ZipFile,Satrec,verify_checksum,HORIZONS,
                                ProcessPoolExecutor,bisect_left,rank,csv,Counter)
ROOT=Path("results/prop-v1")
YEARS=(2025,2024,2023)
EVENTS={"1994-074":"RESURS O1 DEB","2011-037":"FREGAT DEB","2019-063":"YUNHAI 1-02 DEB",
        "2022-151":"CZ-6A DEB","1991-082":"DMSP 5D-2 F11 DEB","1999-057":"CBERS 1 DEB"}


def members():
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        cat={r["NORAD_CAT_ID"]:r for r in csv.DictReader(f)}
    used={cat[r["id"]]["INTLDES"][:8] for p in ROOT.parent.glob("triad*/arcs-*.json") for r in read(p)}
    assert not used.intersection(EVENTS)
    blocked=set(read(ROOT.parent/"s22-v1/lock-v2/blocked.json"))
    ids={}
    for k,r in cat.items():
        g=r["INTLDES"][:8]
        if len(k)!=5 or k in blocked or r["OBJECT_TYPE"]!="DEBRIS" or g in used or len(g)!=8:
            continue
        if g in EVENTS:
            if r["SATNAME"]==EVENTS[g]:
                ids[k.encode()]=(g,"test")
        elif r["SATNAME"] not in EVENTS.values():
            ids[k.encode()]=(g,"validation" if rank(g)%4==0 else "train")
    return ids


def scan(y):
    if (ROOT/f"arcs-{y}.json").exists():
        return
    ids=members()
    tracks={k:{} for k in ids}
    yy=str(y)[2:].encode()
    with ZipFile(RAW/f"tle{y}.txt.zip") as z,z.open(z.namelist()[0]) as f:
        for a in f:
            if a[:2]!=b"1 " or a[2:7] not in ids or a[18:20]!=yy:
                continue
            b=next(f)
            if b[:7]!=b"2 "+a[2:7] or not (a[68:69].isdigit() and b[68:69].isdigit()):
                continue
            try:
                t=float(a[20:32])
                tr=tracks[a[2:7]]
                if t in tr or float(b[52:63])<11:
                    continue
                lines=[v[:69].decode() for v in (a,b)]
                verify_checksum(*lines)
                tr[t]=lines
            except ValueError:
                continue
    rows=[]
    labels={}
    for key,tr in tracks.items():
        g,split=ids[key]
        times=sorted(tr)
        last=-100
        count=0
        for i,t in enumerate(times):
            if t-last<7:
                continue
            j=bisect_left(times,t-14)
            if i-j<2 or t-times[j]<7.001:
                continue
            s=Satrec.twoline2rv(*tr[t])
            per=s.radiusearthkm*(s.a*(1-s.ecco)-1)
            if not 155<=per<300 or s.radiusearthkm*(s.a*(1+s.ecco)-1)>2050:
                continue
            uid=f"{y}-{key.decode()}-p{count}"
            targets={}
            for h,tol in HORIZONS.items():
                m=bisect_left(times,t+h)
                u=min(times[m-1:m+1],key=lambda d:abs(d-t-h))
                if abs(u-t-h)<=tol:
                    targets[str(h)]=u
            rows.append(dict(uid=uid,id=key.decode(),event=g,split=split,year=y,day=t,per=per,
                             tle=[tr[d] for d in times[j:i+1]],targets=targets))
            labels[uid]={h:tr[u] for h,u in targets.items()}
            last=t
            count+=1
            if split=="test" or count==4:
                break
    lock(ROOT/f"labels-{y}.json",labels)
    lock(ROOT/f"arcs-{y}.json",rows)
    print(y,Counter(r["split"] for r in rows),Counter(r["event"] for r in rows if r["split"]=="test"),flush=True)


if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(scan,YEARS))
