"""Build independent March 2021 cohorts and an optional extended CZ-6A window."""
import argparse
import csv
from collections import defaultdict,Counter
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from sgp4.api import Satrec
from sgp4.conveniences import sat_epoch_datetime
from debris.import_spacetrack import sha256
from debris.prepare import RAW,CLEAN,utc,DAY,transform,atomic
from debris.run import prefix
from debris.report import read
from research.catalogue_reference import save_csv,label,TOLERANCE
from research.cz6a_data import START

EVENTS={"noaa17":("2002-032","NOAA 17 DEB",utc("2021-03-10T07:11:00+00:00")),
        "yunhai":("2019-063","YUNHAI 1-02 DEB",utc("2021-03-18T07:41:00+00:00")),
        "cz6a":("2022-151","CZ-6A DEB",START)}


def root(event):
    return Path("results")/(event+"-426d")


def extract(path,members,folder):
    saved=folder/(path.stem+".csv")
    if saved.exists():
        return saved
    tmp=saved.with_suffix(".part")
    with ZipFile(path) as z,tmp.open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["id","epoch","one","two"])
        for entry in z.infolist():
            if entry.is_dir() or Path(entry.filename).suffix.lower() not in ("",".txt",".tle",".2le",".3le"):
                continue
            with z.open(entry) as lines:
                first=None
                for line in lines:
                    if line.startswith(b"1 "):
                        first=line if line[2:7].decode(errors="replace") in members else None
                        continue
                    if first is None:
                        continue
                    one,first=first,None
                    if not line.startswith(b"2 ") or one[2:7]!=line[2:7] or min(len(line.rstrip()),len(one.rstrip()))<69:
                        raise ValueError("Malformed member TLE")
                    a,b=one.decode().rstrip(),line.decode().rstrip()
                    s=Satrec.twoline2rv(a,b)
                    assert s.satnum==int(a[2:7])
                    writer.writerow([s.satnum,sat_epoch_datetime(s).timestamp(),a,b])
    tmp.replace(saved)
    return saved


def build(name,members,files,config):
    folder=root(name)
    folder.mkdir(exist_ok=True)
    start=EVENTS[name][2]
    end=start+426*DAY
    data=defaultdict(dict)
    prior=set(members)&{"38555"}
    counts=Counter()
    for path in files:
        with path.open(newline="") as f:
            for row in csv.DictReader(f):
                k=row["id"]
                if k not in members:
                    continue
                counts["pairs"]+=1
                t=float(row["epoch"])
                if t<start:
                    prior.add(k)
                    counts["before"]+=1
                    continue
                if t>=end or (members[k] and t>=utc(members[k])+DAY):
                    counts["outside"]+=1
                    continue
                if t in data[k]:
                    counts["duplicates"]+=1
                    continue
                s=Satrec.twoline2rv(row["one"],row["two"])
                status,r,v=s.sgp4(s.jdsatepoch,s.jdsatepochF)
                if status or not np.isfinite([*r,*v,s.bstar]).all():
                    counts["invalid"]+=1
                    continue
                data[k][t]=(row,(t,*r,*v,s.bstar))
    for k in prior:
        counts["prior_rows"]+=len(data.pop(k,{}))
    keys=sorted(k for k in data if data[k])
    assert keys
    path=folder/"elements.csv"
    save_csv(path,[data[k][t][0] for k in keys for t in sorted(data[k])])
    tracks=folder/"tracks"
    tracks.mkdir(exist_ok=True)
    audit=[]
    for i in range(0,len(keys),10):
        group=keys[i:i+10]
        arr=transform([data[k][t][1] for k in group for t in sorted(data[k])])
        pos=0
        for k in group:
            n=len(data[k])
            x=arr[pos:pos+n]
            pos+=n
            assert np.all(np.diff(x[:,0])>0) and np.isfinite(x).all()
            dest=tracks/f"{k}.part.npy"
            np.save(dest,x)
            dest.replace(tracks/f"{k}.npy")
            info=prefix(x)
            for h in (7,30):
                row=dict(id=k,horizon=h,n=n,status="short_prefix")
                if x[0,0]+14*DAY>=end:
                    row["status"]="prefix_cut"
                elif info:
                    j=label(x,info[0],h)
                    origin=x[info[0],0]
                    row.update(origin=origin,window_cut=int(origin+(h+TOLERANCE[h])*DAY>=end),status="missing")
                    if j is not None:
                        row.update(status="eligible",epoch=x[j,0],days=(x[j,0]-origin)/DAY)
                audit.append(row)
    for k in sorted(set(members)-set(keys)):
        audit.extend(dict(id=k,horizon=h,n=0,status="prior" if k in prior else "no_history") for h in (7,30))
    save_csv(folder/"eligibility.csv",audit)
    stats={str(h):Counter(r["status"] for r in audit if r["horizon"]==h) for h in (7,30)}
    assert all(sum(x.values())==len(members) for x in stats.values())
    counts["kept"]=sum(len(data[k]) for k in keys)
    assert counts["pairs"]==sum(v for k,v in counts.items() if k!="pairs")
    atomic(folder/"prepared.json",dict(inputs=config,counts=stats,tracks=len(keys),rows=counts["kept"],
         audit=counts,prior=sorted(prior),elements=sha256(path),eligibility=sha256(folder/"eligibility.csv")))
    print(name,stats,counts,flush=True)


def main(supplement):
    events=["cz6a"] if supplement else ["noaa17","yunhai"]
    years=[2022,2023] if supplement else [2021,2022]
    source=RAW/"space-track"
    cache=Path("results")/("transfer-"+str(years[0]))
    cache.mkdir(exist_ok=True)
    paths=[source/f"tle{y}.txt.zip" for y in years]
    snapshot=source/"satcat.csv"
    cfg={p.name:sha256(p) for p in [*paths,snapshot,Path(__file__)]}
    stamp=cache/"inputs.json"
    if stamp.exists() and read(stamp)!=cfg:
        raise ValueError("Input mismatch")
    atomic(stamp,cfg)
    by_name={k:{} for k in events}
    with snapshot.open(encoding="utf-8-sig",newline="") as f:
        for r in csv.DictReader(f):
            for name in events:
                launch,label,_=EVENTS[name]
                if r["OBJECT_TYPE"]=="DEBRIS" and r["SATNAME"].strip().upper()==label and r["INTLDES"].startswith(launch):
                    by_name[name][r["NORAD_CAT_ID"]]=r["DECAY"]
    members=set().union(*by_name.values())
    assert members.isdisjoint(read(CLEAN/"index.json"))
    files=[extract(p,members,cache) for p in paths]
    for name in events:
        if not (root(name)/"prepared.json").exists():
            build(name,by_name[name],files,cfg)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--supplement",action="store_true")
    main(parser.parse_args().supplement)
