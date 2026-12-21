"""Event-separated multi-horizon tracking arcs. No selection on predicted errors."""
import csv,math
from collections import Counter
from bisect import bisect_left
from concurrent.futures import ProcessPoolExecutor
from research.xyz_inventory import RAW,ZipFile,verify_checksum,Satrec,read,lock,Path,rank

ROOT=Path("results/triad-v1")
YEARS=(2008,2019,2009,2022,2024,2007,2010,2018)
EVENTS={(2008,"USA 193 DEB"):"usa193",(2019,"MICROSAT-R DEB"):"microsat",
        (2009,"IRIDIUM 33 DEB"):"collision",(2009,"COSMOS 2251 DEB"):"collision",
        (2022,"COSMOS 1408 DEB"):"cosmos1408",(2024,"RESURS P1 DEB"):"resurs",
        (2024,"CZ-6A DEB"):"cz6a"}
HORIZONS={1:.25,3:.5,7:.5,30:1.}


def members(year):
    energy=read(ROOT.parent/"energy-v2/members.json")
    full={r["id"]:r["split"] for r in read(ROOT.parent/"full-train-v1/split.json") if r["cloud"]=="fengyun"}
    blocked=set(read(ROOT.parent/"s22-v1/lock-v2/blocked.json"))
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        cat=list(csv.DictReader(f))
    groups={}
    reserved={r["INTLDES"][:8] for r in cat if any(r["SATNAME"]==k[1] for k in EVENTS)}
    for r in cat:
        k=r["NORAD_CAT_ID"]
        launch=r["INTLDES"][:8]
        if len(k)!=5 or k in blocked or r["OBJECT_TYPE"]!="DEBRIS":
            continue
        event=EVENTS.get((year,r["SATNAME"]))
        if event and (event!="cz6a" or launch=="2024-140"):
            if event in ("collision","cz6a","cosmos1408") and rank(k)%10:
                continue
            groups[k.encode()]=(event,"test")
        elif launch not in reserved:
            if k in energy and energy[k][1] in ("train","validation"):
                groups[k.encode()]=(launch,energy[k][1])
            elif k in full and full[k] in ("train","validation") and year in (2007,2022,2024):
                groups[k.encode()]=("fengyun",full[k])
    return groups


def collect(year):
    path=ROOT/f"arcs-{year}.json"
    if path.exists():
        return
    ids=members(year)
    tracks={k:{} for k in ids}
    yy=str(year)[2:].encode()
    with ZipFile(RAW/f"tle{year}.txt.zip") as z,z.open(f"tle{year}.txt") as f:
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
        count=0
        last=-100
        for i,t in enumerate(times):
            if t-last<45 or (event=="cosmos1408" and t<152):
                continue
            left=bisect_left(times,t-14)
            if i-left<2 or t-times[left]<7.001:
                continue
            sat=Satrec.twoline2rv(*tr[t])
            per=sat.radiusearthkm*(sat.a*(1-sat.ecco)-1)
            if not 155<=per or sat.radiusearthkm*(sat.a*(1+sat.ecco)-1)>2050:
                continue
            if split!="test" and per>=500 and (count or rank(k+str(year))%12):
                continue
            uid=f"{year}-{k}-{count}"
            targets={}
            for h,tol in HORIZONS.items():
                m=bisect_left(times,t+h)
                u=min(times[m-1:m+1],key=lambda v:abs(v-t-h))
                if abs(u-t-h)<=tol:
                    targets[str(h)]=u
            # Only one preselected test origin even if all matches are missing.
            rows.append(dict(uid=uid,id=k,year=year,event=event,split=split,per=per,
                             tle=[tr[v] for v in times[left:i+1]],day=t,targets=targets))
            labels[uid]={h:tr[u] for h,u in targets.items()}
            last=t
            count+=1
            if split=="test" or count==3:
                break
    lock(ROOT/f"labels-{year}.json",labels)
    lock(path,rows)
    print(year,Counter((r["split"],r["per"]<445) for r in rows),flush=True)


if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        list(pool.map(collect,YEARS))
