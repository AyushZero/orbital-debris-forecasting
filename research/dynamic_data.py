"""Year-stratified development histories and unopened later parent groups."""
from research.transfer_solar import (RAW,Satrec,verify_checksum,sat_epoch_datetime,DAY,ZipFile,
    lock,read,FULL,atomic,ProcessPoolExecutor,datetime,timezone,Counter,job)
from research.transfer_geometry import one
from pathlib import Path
import csv
import sys

ROOT=Path("results/dynamic-v1")
GROUPS=set("""2013-065 1995-058 2015-020 2014-080 2011-068 1985-066 1965-065 2018-031
2003-049 2008-056 1991-033 1968-069 1985-013 2010-027 2009-072 1982-051 1963-049
2010-059 2008-026 1965-073 2021-041 2008-053 1985-100 2005-024 2004-035 2009-061
2011-039 1982-118 2020-067 2007-042 1988-039 2012-029 1985-097 1992-076 1994-023
2013-037 1964-083""".split())


def select(year):
    test=year==2025
    members={r["id"]:r for r in read(FULL/"split.json") if r["split"] in ("train","validation")}
    if test:
        prior=set(read(Path("results/s22-v1/lock-v2/blocked.json")))|set(read(Path("data/clean/index.json")))|set(members)
        for file in Path("results").glob("**/members.csv"):
            with file.open(encoding="utf-8-sig") as f:
                prior.update(r.get("id") or r.get("NORAD_CAT_ID") for r in csv.DictReader(f))
        for file in ("inputs.json","confirmation/inputs.json"):
            prior.update(r["id"] for r in read(Path("results/transfer-v3")/file))
        with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
            members={r["NORAD_CAT_ID"]:dict(split="external",cloud=r["INTLDES"][:8]) for r in csv.DictReader(f)
                     if r["OBJECT_TYPE"]=="DEBRIS" and r["INTLDES"][:8] in GROUPS}
        assert not prior.intersection(members)
    tracks={k.encode():{} for k in members}
    targets={k:datetime(year,1+int(k)%10,16,tzinfo=timezone.utc).timestamp() for k in tracks}
    yy=str(year)[2:].encode()
    with ZipFile(RAW/f"tle{year}.txt.zip") as z,z.open(z.namelist()[0]) as f:
        for a in f:
            if a[:2]!=b"1 " or a[2:7] not in tracks or a[18:20]!=yy:
                continue
            k=a[2:7]
            b=next(f)
            if b[:7]!=b"2 "+k or not (a[68:69].isdigit() and b[68:69].isdigit()):
                continue
            if not -15<=float(a[20:32])-datetime.fromtimestamp(targets[k],timezone.utc).timetuple().tm_yday<=32:
                continue
            lines=[s[:69].decode() for s in (a,b)]
            try:
                verify_checksum(*lines)
                t=sat_epoch_datetime(Satrec.twoline2rv(*lines)).timestamp()
            except ValueError:
                continue
            tracks[k].setdefault(t,lines)
    rows=[]
    labels={}
    for key,data in tracks.items():
        k=key.decode()
        end=targets[key]
        prefix=sorted(t for t in data if end-14*DAY<=t<=end)
        if len(prefix)<3 or prefix[-1]-prefix[0]<7*DAY:
            continue
        origin=prefix[-1]
        sat=Satrec.twoline2rv(*data[origin])
        per,apo=[sat.radiusearthkm*(sat.a*(1+sign*sat.ecco)-1) for sign in (-1,1)]
        if per<=120 or apo>2100:
            continue
        epochs={}
        for h,tol in [(7,.5),(30,1.)]:
            t=min(data,key=lambda t:abs(t-origin-h*DAY))
            if abs(t-origin-h*DAY)<=tol*DAY:
                epochs[str(h)]=t
        if epochs:
            row=dict(id=k,cloud=members[k]["cloud"],split=members[k]["split"],origin=origin,
                     epochs=epochs,tle=[data[t] for t in prefix])
            labels[k]={h:data[t] for h,t in epochs.items()}
            if not test:
                row["labels"]=labels[k]
            rows.append(row)
    if test:
        lock(ROOT/"labels.json",labels)
    return rows


def work(r):
    path=ROOT/"cache"/(r["split"]+"-"+r["id"]+".json")
    if path.exists():
        return read(path)
    rows=one(r) if r["split"]=="external" else job(r)
    atomic(path,rows)
    return rows


if __name__=="__main__":
    year=int(sys.argv[1])
    assert year in (2024,2025)
    (ROOT/"cache").mkdir(parents=True,exist_ok=True)
    path=ROOT/f"inputs-{year}.json"
    if not path.exists():
        lock(path,select(year))
    rows=read(path)
    print(Counter(r["split"] for r in rows),flush=True)
    with ProcessPoolExecutor(4) as pool:
        data=[]
        for i,batch in enumerate(pool.map(work,rows,chunksize=4),1):
            data.extend(batch)
            if i%300==0:
                print(i,len(data),flush=True)
    lock(ROOT/f"states-{year}.json",data)
    print(len(data))
