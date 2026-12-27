"""Conservative exposure audit and timing-only inventory. Never decode candidate states."""
import csv, re, json, hashlib, os, zipfile, datetime as dt
from pathlib import Path
from collections import defaultdict, Counter
from concurrent.futures import ThreadPoolExecutor

ROOT=Path("results")
OUT=ROOT/"r12-v1"
RAW=Path("data/raw/space-track")
def csvout(name,rows):
    with (OUT/name).open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def scan():
    cat={r["NORAD_CAT_ID"]:r["INTLDES"][:8] for r in csv.DictReader((RAW/"satcat.csv").open()) if r["OBJECT_TYPE"]=="DEBRIS"}
    events=[]
    for line in (OUT/"events.html").read_text(encoding="utf8").splitlines():
        x=[re.sub("<[^>]+>","",a).strip() for a in re.findall("<TD[^>]*>(.*?)</TD>",line,re.I)]
        if len(x)<15 or not re.match(r"\d{4}-\d{3}",x[1]): continue
        events.append(dict(launch=x[1][:8],parent=x[6],epoch=x[8],kind=x[10],catalogue_count=x[14]))
    counts=Counter(cat.values())
    pool={e["launch"] for e in events if e["epoch"][:4].isdigit() and 2005<=int(e["epoch"][:4])<=2026}
    pool.update(g for g,n in counts.items() if n>=30)
    ids={i:g for i,g in cat.items() if g in pool}
    csvout("families.csv",events)
    csvout("quarantine.csv",[dict(id=i,launch=g) for i,g in sorted(ids.items())])
    def archive(y):
        times=defaultdict(set)
        wanted={i.encode():i for i in ids if len(i)<=5}
        year=(dt.date(y,1,1)-dt.date(2000,1,1)).days-1
        with zipfile.ZipFile(RAW/f"tle{y}.txt.zip") as z,z.open(z.namelist()[0]) as f:
            # Only first-line catalogue numbers and epochs, never line 2.
            pattern=re.compile(rb"(?m)^1 (.....).{11}"+str(y)[2:].encode()+rb"(\d{3}\.\d{8})")
            while chunk:=f.read(4194304):
                for i,t in pattern.findall(chunk+f.readline()):
                    if i in wanted: times[wanted[i]].add(year+float(t))
        print(y,len(times),flush=True)
        return times
    alltimes=defaultdict(list)
    with ThreadPoolExecutor(3) as pool_:
        for data in pool_.map(archive,range(2005,2026)):
            for i,v in data.items(): alltimes[i].extend(sorted(v))
    from bisect import bisect_right,bisect_left
    rows=[]
    for i,g in ids.items():
        t=alltimes[i]
        if not t: continue
        j=bisect_right(t,t[0]+14)-1
        ok=j>=2 and t[j]-t[0]>=7
        rows.append(dict(id=i,launch=g,first=str(dt.date(2000,1,1)+dt.timedelta(days=int(t[0]))),prefix=int(ok),
            **{f"d{h}":int(ok and bisect_left(t,t[j]+h-1)<bisect_right(t,t[j]+h+1)) for h in (30,90,180)}))
    csvout("timing.csv",rows)

if __name__=="__main__": scan()
