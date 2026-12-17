"""Resume annual extracts, including older fixed-width records without a checksum."""
from research.calendar_extract import OUT,MEMBERS,RAW,YEARS,extract,digest,log,load,seal,ZipFile,Path,ProcessPoolExecutor
import json
from collections import Counter


def historical(y):
    folder=OUT/str(y)
    folder.mkdir(exist_ok=True)
    src=RAW/f"tle{y}.txt.zip"
    seal(folder/"legacy.json",dict(script=digest(Path(__file__)),source=digest(src),members=digest(MEMBERS)))
    dest=folder/"pairs.txt"
    receipt=folder/"extracted.json"
    if receipt.exists():
        assert json.loads(receipt.read_text())["hash"]==digest(dest)
        return y,"verified"
    ids={r["id"].encode() for r in load(MEMBERS)}
    tmp=folder/"legacy.part"
    counts=Counter()
    with ZipFile(src) as z,tmp.open("wb") as f:
        info,=z.infolist()
        with z.open(info) as lines:
            one=None
            for x in lines:
                if x.startswith(b"1 "):
                    if one: counts["orphan"]+=1
                    one=x if x[2:7] in ids else None
                    counts["first_lines"]+=1
                elif one and x.startswith(b"2 "):
                    a,b=one.rstrip().rstrip(b"\\").rstrip(),x.rstrip()
                    one=None
                    if a[2:7]!=b[2:7] or min(len(a),len(b))<68:
                        counts["invalid"]+=1
                        continue
                    counts["missing_checksum"]+=int(min(len(a),len(b))==68)
                    counts["selected"]+=1
                    f.write(a[:69]+b"\n"+b[:69]+b"\n")
            counts["orphan"]+=int(one is not None)
    tmp.replace(dest)
    seal(receipt,dict(hash=digest(dest),member=info.filename,crc=info.CRC,**counts))
    return y,dict(counts)


def run(y):
    return historical(y) if y<2020 else extract(y)


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=2) as pool:
        for y,n in pool.map(run,YEARS):
            log(f"H09b2 {y} {n}. Resume python -m research.calendar_archives.")

