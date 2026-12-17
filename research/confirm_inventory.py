"""Catalogue inventory and annual extraction. No propagation or error labels."""
import csv,hashlib,json
from collections import defaultdict,Counter
from pathlib import Path
from zipfile import ZipFile
from datetime import datetime,timezone
from sgp4.api import Satrec
from sgp4.conveniences import sat_epoch_datetime

ROOT=Path("results/confirm-v1")
RAW=Path("data/raw/space-track")
GROUPS={"noaa16":("2000-055","NOAA 16 DEB"),"cosmos1275":("1981-053","COSMOS 1275 DEB"),
        "fregat":("2011-037","FREGAT DEB"),"dmsp13":("1995-015","DMSP 5D-2 F13 DEB")}
USED={"1999-025","1993-036","2022-151","1982-092","1997-051","1994-074","2002-032","2019-063"}
START=datetime(2022,10,1,tzinfo=timezone.utc).timestamp()
DAY=86400


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def seal(p,obj):
    if p.exists():
        if json.loads(p.read_text())!=obj:
            raise ValueError(f"Mismatch {p}")
    else:
        tmp=p.with_suffix(".tmp")
        tmp.write_text(json.dumps(obj,indent=2))
        tmp.replace(p)


def save(p,rows):
    tmp=p.with_suffix(".part")
    with tmp.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    tmp.replace(p)


def extract(path,members):
    out=ROOT/(path.stem+".csv")
    receipt=out.with_suffix(".json")
    if receipt.exists():
        seal(receipt,dict(source=digest(path),table=digest(out)))
        return
    tmp=out.with_suffix(".part")
    with ZipFile(path) as z,tmp.open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["group","id","epoch","one","two"])
        for info in z.infolist():
            if info.is_dir(): continue
            with z.open(info) as lines:
                prev=None
                for line in lines:
                    if line.startswith(b"1 "):
                        prev=line if line[2:7] in members else None
                    elif prev is not None and line.startswith(b"2 "):
                        assert prev[2:7]==line[2:7]
                        one,two=prev.decode().rstrip(),line.decode().rstrip()
                        s=Satrec.twoline2rv(one,two)
                        assert s.satnum==int(prev[2:7])
                        epoch=sat_epoch_datetime(s).timestamp()
                        if START<=epoch<START+426*DAY:
                            writer.writerow([members[prev[2:7]],s.satnum,epoch,one,two])
                        prev=None
    tmp.replace(out)
    seal(receipt,dict(source=digest(path),table=digest(out)))
    with Path("TASKS.md").open("a",encoding="utf8") as f:
        f.write(f"\n- H06b annual extract {out} saved with hashes. Resume python -m research.confirm_inventory.\n")


def main():
    ROOT.mkdir(exist_ok=True)
    cat=RAW/"satcat.csv"
    seal(ROOT/"sources.json",dict(code=digest(Path(__file__)),catalogue=digest(cat)))
    groups=defaultdict(list)
    with cat.open(encoding="utf-8-sig",newline="") as f:
        for r in csv.DictReader(f):
            if r["OBJECT_TYPE"]=="DEBRIS":
                groups[r["INTLDES"][:8],r["SATNAME"].strip()].append(r)
    rows=[dict(launch=k[0],name=k[1],total=len(v),previously_used=int(k[0] in USED),
               possible=sum(not r["DECAY"] or r["DECAY"]>="2022-10-01" for r in v if r["LAUNCH"]<"2023-12-01"))
          for k,v in groups.items()]
    save(ROOT/"inventory.csv",sorted(rows,key=lambda r:-r["possible"]))
    members={}
    listing=[]
    for g,key in GROUPS.items():
        assert key[0] not in USED
        for r in groups[key]:
            k=r["NORAD_CAT_ID"]
            assert k.encode() not in members and len(k)==5
            members[k.encode()]=g
            listing.append(dict(group=g,id=k,object_id=r["INTLDES"],decay=r["DECAY"]))
    save(ROOT/"members.csv",listing)
    print(Counter(members.values()),flush=True)
    for y in (2022,2023):
        extract(RAW/f"tle{y}.txt.zip",members)
    print("done")


if __name__=="__main__":
    main()
