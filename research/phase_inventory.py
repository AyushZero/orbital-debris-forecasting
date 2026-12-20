"""Availability only, no propagation labels. Count first complete arcs in local years."""
from pathlib import Path
from zipfile import ZipFile
import csv
import json
from math import pi

RAW = Path("data/raw/space-track")
OUT = Path("results/phase-study-v1")


def inventory(year,names):
    blocked = set(json.loads(Path("results/s22-v1/lock-v2/blocked.json").read_text()))
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as stream:
        groups = {r["NORAD_CAT_ID"].encode():r["INTLDES"][:8] for r in csv.DictReader(stream)
                  if names.get(r["INTLDES"][:8])==r["SATNAME"] and r["OBJECT_TYPE"]=="DEBRIS"
                  and r["NORAD_CAT_ID"] not in blocked}
    tracks = {k:{} for k in groups}
    with ZipFile(RAW/f"tle{year}.txt.zip") as z,z.open(f"tle{year}.txt") as stream:
        for a in stream:
            if a[:2]!=b"1 " or a[2:7] not in tracks or int(a[18:20])!=year%100:
                continue
            b = next(stream)
            if b[:2]!=b"2 " or b[2:7]!=a[2:7]:
                continue
            n = float(b[52:63])*2*pi/86400
            peri = (398600.8/n**2)**(1/3)*(1-float(b[26:33])*1e-7)-6378.135
            tracks[a[2:7]][float(a[20:32])] = peri
    for group,name in names.items():
        result = dict(year=year,group=group,name=name,observed=0,prefix=0,low=0,day7=0,day30=0)
        for k,t in tracks.items():
            if not t or groups[k]!=group:
                continue
            result["observed"]+=1
            prefix = sorted(d for d in t if d<=min(t)+14)
            if len(prefix)<3 or prefix[-1]-prefix[0]<7:
                continue
            result["prefix"]+=1
            origin = prefix[-1]
            if 120<t[origin]<445:
                result["low"]+=1
                for h,tol in [(7,.5),(30,1)]:
                    result[f"day{h}"]+=int(any(abs(d-origin-h)<=tol for d in t))
        print(result,flush=True)
        yield result


if __name__=="__main__":
    rows = [*inventory(2008,{"2006-057":"USA 193 DEB"}),
            *inventory(2019,{"2018-084":"H-2A DEB","2012-044":"BREEZE-M DEB",
                              "2009-042":"BREEZE-M DEB","2001-049":"PSLV DEB","2019-006":"MICROSAT-R DEB"})]
    (OUT/"availability.json").write_text(json.dumps(rows,indent=2))
