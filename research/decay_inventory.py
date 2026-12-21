"""Two named debris clouds held out in their entirety, selected by launch and name."""
import csv
from research.xyz_inventory import RAW,scan,read,ROOT as XYZ

ROOT=XYZ.parent/"decay-v1"
EVENTS={2008:("2006-057","USA 193 DEB"),2019:("2019-006","MICROSAT-R DEB")}

if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        cat=list(csv.DictReader(f))
    for y,(g,name) in EVENTS.items():
        ids={r["NORAD_CAT_ID"]:(g,"external") for r in cat
             if r["INTLDES"][:8]==g and r["SATNAME"]==name and r["OBJECT_TYPE"]=="DEBRIS"}
        if not (ROOT/f"labels-{y}.json").exists():
            scan(y,ids,ROOT,True)
