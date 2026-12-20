"""Qualify archive membership and lock only prefixes and target timestamps."""
import csv
import json
from collections import Counter,defaultdict
from pathlib import Path
from zipfile import ZipFile
import numpy as np
from sgp4.api import Satrec
from sgp4.io import verify_checksum
from sgp4.conveniences import sat_epoch_datetime
from research.free_orbit import OUT,ROOT,DAY,atomic
from research.full_train import digest,lock
from debris.prepare import utc

RAW = Path("data/raw/space-track")
GROUPS = {2008:{"2006-026":"COSMOS 2421 DEB","2006-057":"USA 193 DEB"},
          2019:{"2012-044":"BREEZE-M DEB","2001-049":"PSLV DEB","2019-006":"MICROSAT-R DEB"}}


def archive(year,groups,prior,weather):
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        ids = {r["NORAD_CAT_ID"]:r["INTLDES"][:8] for r in csv.DictReader(f)
               if r["OBJECT_TYPE"]=="DEBRIS" and groups.get(r["INTLDES"][:8])==r["SATNAME"]}
    stats = {g:Counter() for g in groups}
    tracks = defaultdict(dict)
    path = RAW/f"tle{year}.txt.zip"
    with ZipFile(path) as z,z.open(f"tle{year}.txt") as stream:
        for line in stream:
            if line[:2]!=b"1 " or line[18:20]!=f"{year%100:02d}".encode():
                continue
            k = line[2:7].decode()
            if k not in ids or k in prior:
                continue
            c = stats[ids[k]]
            a,b = line[:69].decode(),next(stream)[:69].decode()
            if b[:2]!="2 " or b[2:7]!=k or len(a)!=69 or len(b)!=69 or not (a[-1]+b[-1]).isdigit():
                c["malformed"]+=1
                continue
            try:
                verify_checksum(a,b)
                t = sat_epoch_datetime(Satrec.twoline2rv(a,b)).timestamp()
            except ValueError:
                c["invalid"]+=1
                continue
            if t in tracks[k]:
                c["duplicate"]+=1
                continue
            tracks[k][t] = (a,b)
    for g in groups:
        c = stats[g]
        keys = {k for k,v in ids.items() if v==g}
        c.update(members=len(keys),excluded=len(keys&prior))
        data = []
        for k in sorted(keys-prior):
            days = sorted(tracks[k])
            if not days:
                continue
            c["observed"]+=1
            prefix = [t for t in days if t<=days[0]+14*DAY]
            origin = prefix[-1]
            if len(prefix)<3 or origin-prefix[0]<7*DAY or origin+31*DAY>=utc(f"{year+1}-01-01"):
                continue
            if not all(str(d) in weather for d in range(int(prefix[0]//DAY)-81,int(origin//DAY))):
                c["missing_weather"]+=1
                continue
            sat = Satrec.twoline2rv(*tracks[k][origin])
            peri = sat.a*sat.radiusearthkm*(1-sat.ecco)-sat.radiusearthkm
            if not 120<peri<2100:
                c["domain"]+=1
                continue
            c["prefix"]+=1
            c["low"]+=int(peri<445)
            epochs = {}
            for h,tol in ((7,.5),(30,1)):
                t = min(days,key=lambda t:abs(t-origin-h*DAY))
                if abs(t-origin-h*DAY)<=tol*DAY:
                    epochs[str(h)] = t
                    c[str(h)]+=1
                    c[f"low{h}"]+=int(peri<445)
            data.append(dict(id=k,group=g,peri=peri,origin=origin,epochs=epochs,
                             tle=[tracks[k][t] for t in prefix]))
        file = OUT/(g+"-v2.json")
        if not file.exists():
            atomic(file,data)
        print(g,c,flush=True)
    return stats


if __name__=="__main__":
    prior = set(json.loads(Path("results/s22-v1/lock-v2/blocked.json").read_text()))
    prior.update(json.loads(Path("data/clean/index.json").read_text()))
    files = sorted(Path("results").glob("**/members.csv"))
    for file in files:
        with file.open(encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                prior.add(r.get("id") or r.get("NORAD_CAT_ID"))
    weather = json.loads(Path("data/clean/weather.json").read_text())
    receipt = dict(prior_files=len(files),sources={str(p):digest(p) for p in
                    [RAW/"satcat.csv",RAW/"tle2008.txt.zip",RAW/"tle2019.txt.zip",*files]})
    for year,groups in GROUPS.items():
        receipt.update(archive(year,groups,prior,weather))
    lock(OUT/"coverage-v2.json",receipt)
