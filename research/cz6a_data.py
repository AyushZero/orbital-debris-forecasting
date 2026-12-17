"""Isolated input cohort for the 2022 CZ-6A transfer test."""
from collections import Counter,defaultdict
from pathlib import Path
import csv
from zipfile import ZipFile
from sgp4.api import Satrec
from sgp4.conveniences import sat_epoch_datetime
import numpy as np
from debris.import_spacetrack import sha256
from debris.prepare import RAW,CLEAN,DAY,utc,transform,atomic
from debris.run import prefix
from debris.report import read
from research.catalogue_reference import label,save_csv,TOLERANCE

OUT=Path("results/cz6a-v1")
START=utc("2022-11-12T05:29:00+00:00")
END=utc("2023-01-01")
H=(7,30)


def collect(archive,members,counts):
    kept=defaultdict(dict)
    with ZipFile(archive) as bundle:
        for entry in bundle.infolist():
            if entry.is_dir() or Path(entry.filename).suffix.lower() not in ("",".txt",".tle",".2le",".3le"):
                continue
            first=None
            with bundle.open(entry) as lines:
                for line in lines:
                    if line.startswith(b"1 "):
                        first=line if line[2:7].decode("ascii",errors="replace") in members else None
                        continue
                    if first is None:
                        continue
                    one,first=first,None
                    if not line.startswith(b"2 ") or line[2:7]!=one[2:7]:
                        counts["unpaired"]+=1
                        continue
                    counts["pairs"]+=1
                    k=line[2:7].decode()
                    a,b=one.decode().rstrip(),line.decode().rstrip()
                    if min(len(a),len(b))<69:
                        counts["short"]+=1
                        continue
                    s=Satrec.twoline2rv(a,b)
                    assert s.satnum==int(k)
                    t=sat_epoch_datetime(s).timestamp()
                    if not START<=t<END or (members[k] and t>=utc(members[k])+DAY):
                        counts["outside"]+=1
                        continue
                    if t in kept[k]:
                        counts["duplicates"]+=1
                        continue
                    code,r,v=s.sgp4(s.jdsatepoch,s.jdsatepochF)
                    if code or not np.isfinite([*r,*v,s.bstar]).all():
                        counts["invalid"]+=1
                        continue
                    kept[k][t]=dict(id=k,epoch=t,one=a,two=b)
                    counts["kept"]+=1
    return [kept[k][t] for k in sorted(kept) for t in sorted(kept[k])]


def main():
    OUT.mkdir(exist_ok=True)
    source=RAW/"space-track"
    satcat=source/"satcat.csv"
    archive=source/"tle2022.txt.zip"
    sig=dict(satcat=sha256(satcat),archive=sha256(archive),script=sha256(Path(__file__)))
    assert all(sig[k]==read(RAW/"annual-2022.json")["inputs"][k] for k in ("satcat","archive"))
    stamp=OUT/"inputs.json"
    if stamp.exists() and read(stamp)!=sig:
        raise ValueError("Changed inputs. Preserve prior results.")
    atomic(stamp,sig)
    with satcat.open(encoding="utf-8-sig",newline="") as f:
        members={r["NORAD_CAT_ID"]:r["DECAY"] for r in csv.DictReader(f)
                 if r["INTLDES"].startswith("2022-151") and r["OBJECT_TYPE"]=="DEBRIS"
                 and r["SATNAME"].strip().upper()=="CZ-6A DEB"}
    assert len(members)==800 and set(members).isdisjoint(read(CLEAN/"index.json"))
    path=OUT/"elements.csv"
    if not path.exists():
        counts=Counter()
        elements=collect(archive,members,counts)
        assert counts["pairs"]==sum(counts[k] for k in ("short","outside","duplicates","invalid","kept"))
        atomic(OUT/"raw-counts.json",counts)
        save_csv(path,elements)
    grouped=defaultdict(list)
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            s=Satrec.twoline2rv(row["one"],row["two"])
            code,r,v=s.sgp4(s.jdsatepoch,s.jdsatepochF)
            assert not code
            grouped[row["id"]].append((float(row["epoch"]),*r,*v,s.bstar))
    tracks=OUT/"tracks"
    tracks.mkdir(exist_ok=True)
    keys=sorted(grouped)
    audit=[]
    for start in range(0,len(keys),48):
        batch=keys[start:start+48]
        arr=transform([r for k in batch for r in grouped[k]])
        pos=0
        for k in batch:
            n=len(grouped[k])
            x=arr[pos:pos+n]
            pos+=n
            assert np.all(np.diff(x[:,0])>0) and np.isfinite(x).all()
            tmp=tracks/f"{k}.part.npy"
            np.save(tmp,x)
            tmp.replace(tracks/f"{k}.npy")
            info=prefix(x)
            for h in H:
                row=dict(id=k,horizon=h,n=n,status="short_prefix")
                if x[0,0]+14*DAY>=END:
                    row.update(status="prefix_cut")
                elif info:
                    i=info[0]
                    j=label(x,i,h)
                    cut=x[i,0]+(h+TOLERANCE[h])*DAY>=END
                    row.update(origin=x[i,0],window_cut=int(cut),status="missing")
                    if j is not None:
                        row.update(status="eligible",epoch=x[j,0],days=(x[j,0]-x[i,0])/DAY)
                audit.append(row)
    for k in sorted(set(members)-set(keys)):
        audit.extend(dict(id=k,horizon=h,n=0,status="no_history") for h in H)
    save_csv(OUT/"eligibility.csv",audit)
    stats={str(h):Counter(r["status"] for r in audit if r["horizon"]==h) for h in H}
    assert all(sum(v.values())==len(members) for v in stats.values())
    atomic(OUT/"prepared.json",dict(counts=stats,tracks=len(keys),rows=sum(map(len,grouped.values())),
             elements=sha256(path),eligibility=sha256(OUT/"eligibility.csv")))
    print(read(OUT/"prepared.json"))


if __name__=="__main__":
    main()
