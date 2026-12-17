"""Stream four TLE vintages into bounded, resumable group extracts."""
import csv,json
from pathlib import Path
from zipfile import ZipFile
from concurrent.futures import ProcessPoolExecutor
from research.confirm_inventory import RAW,digest,seal
from research.confirm_times import load

OUT=Path("results/calendar-v1")
MEMBERS=Path("results/confirm-v1/members.csv")
YEARS=(2018,2019,2024,2025)


def log(s):
    print(s,flush=True)
    with Path("TASKS.md").open("a",encoding="utf8") as f:
        f.write("\n- "+s+"\n")


def extract(year):
    path=RAW/f"tle{year}.txt.zip"
    base=OUT/str(year)
    base.mkdir(exist_ok=True)
    source=dict(archive=digest(path),membership=digest(MEMBERS),script=digest(Path(__file__)))
    seal(base/"source.json",source)
    dest=base/"pairs.txt"
    receipt=base/"extracted.json"
    if receipt.exists():
        assert json.loads(receipt.read_text())["hash"]==digest(dest)
        return year,"verified"
    ids={r["id"].encode() for r in load(MEMBERS)}
    tmp=base/"pairs.part"
    count=0
    total=0
    with ZipFile(path) as z,tmp.open("wb") as out:
        members=[i for i in z.infolist() if not i.is_dir()]
        assert len(members)==1
        info=members[0]
        assert Path(info.filename).name==f"tle{year}.txt"
        with z.open(info) as f:
            pending=None
            for line in f:
                if line.startswith(b"1 "):
                    if pending is not None: raise ValueError("Orphan selected element")
                    total+=1
                    if line[2:7] in ids:
                        pending=line
                elif pending is not None and line.startswith(b"2 "):
                    assert pending[2:7]==line[2:7] and min(len(pending.rstrip()),len(line.rstrip()))>=69
                    out.write(pending[:69]+b"\n"+line[:69]+b"\n")
                    pending=None
                    count+=1
            assert pending is None and count>0
    tmp.replace(dest)
    seal(receipt,dict(hash=digest(dest),selected=count,first_lines=total,member=info.filename,crc=info.CRC))
    return year,count


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=2) as pool:
        for year,n in pool.map(extract,YEARS):
            log(f"H09b {year} CRC and extraction verified, pairs {n}. Resume python -m research.calendar_extract.")

