"""Pick whole new launches with no prior membership, and harvest low perigee windows."""
import csv, re, hashlib, sys
from collections import Counter
from research.dynamic_data import RAW,ROOT as OLD,FULL,Path,ZipFile,verify_checksum,Satrec,sat_epoch_datetime,DAY,read,lock
from bisect import bisect_left
ROOT=OLD.parent/"cartesian-v1"


def rank(k):
    return int(hashlib.sha256(("motion-v1/"+k).encode()).hexdigest(),16)


def members():
    ROOT.mkdir(exist_ok=True)
    path=ROOT/"members.json"
    if path.exists():
        return read(path)
    text="".join(p.read_text(errors="ignore") for p in Path("research").glob("*.py"))+Path("TASKS.md").read_text(errors="ignore")
    used=set(re.findall(r"\d{4}-\d{3}",text))
    prior=set(read(Path("results/s22-v1/lock-v2/blocked.json")))|set(read(Path("data/clean/index.json")))
    for p in (OLD/"inputs-2025.json",OLD.parent/"transfer-v3/inputs.json",OLD.parent/"transfer-v3/confirmation/inputs.json"):
        prior.update(r["id"] for r in read(p))
    for p in Path("results").glob("**/members.csv"):
        with p.open(encoding="utf-8-sig") as f:
            prior.update(r.get("id") or r.get("NORAD_CAT_ID") for r in csv.DictReader(f))
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        cat={r["NORAD_CAT_ID"]:r for r in csv.DictReader(f)}
    used.update(r["INTLDES"][:8] for k,r in cat.items() if k in prior)
    result={}
    for k,r in cat.items():
        g=r["INTLDES"][:8]
        if (g in used or len(g)!=8 or r["OBJECT_TYPE"]!="DEBRIS" or int(k)>99999
             or (r["DECAY"] and r["DECAY"]<"2021") or r["LAUNCH"]>"2025-12-31"):
            continue
        result[k]=[g,"external" if rank(g)%3 else "train"]
    for r in read(FULL/"split.json"):
        if r["split"]=="train":
            result[r["id"]]=[r["cloud"],"train"]
    lock(path,result)
    return result


def scan(year):
    ids=members()
    tracks={k.encode():{} for k in ids if year!=2025 or ids[k][1]=="external"}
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
                if year==2025 and split=="external" and rank(k)%4==0:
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
    lock(ROOT/f"inputs-{year}.json",rows)
    lock(ROOT/f"labels-{year}.json",labels)


if __name__=="__main__":
    members()
    for year in map(int,sys.argv[1:]):
        scan(year)
