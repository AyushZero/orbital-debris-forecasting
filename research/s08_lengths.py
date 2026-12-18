"""Test whether the archive records lacking the trailing checksum change coverage."""
import csv
from pathlib import Path
from zipfile import ZipFile
from unittest.mock import patch
import numpy as np
from sgp4.api import Satrec
from sgp4.conveniences import sat_epoch_datetime
from research.s08_import import SOURCE,MICRO,START,DAY,tr
from research.s08_fit import ROOT,load,save_csv,receipt,g,data,log

INCLUSIVE = ROOT/"micro_inclusive"


def main():
    dest = INCLUSIVE
    dest.mkdir(exist_ok=True)
    sat = data.RAW/"space-track/satcat.csv"
    archive = sat.parent/"tle2019.txt.zip"
    g.verify(SOURCE/"complete.json")
    receipt(dest/"inputs.json",[Path(__file__),SOURCE/"complete.json",archive,sat,Path(tr.__file__)])
    if (dest/"complete.json").exists():
        g.verify(dest/"complete.json")
        return
    with sat.open(encoding="utf-8-sig",newline="") as f:
        members = {r["NORAD_CAT_ID"]:r["DECAY"] for r in csv.DictReader(f)
                   if r["INTLDES"].startswith("2019-006") and r["SATNAME"]=="MICROSAT-R DEB"
                   and r["OBJECT_TYPE"]=="DEBRIS"}
    rejected = {int(r["line"]):r["id"] for r in load(SOURCE/"rejected.csv")}
    strict = load(SOURCE/"raw.csv")
    existing = {(r["id"],float(r["epoch"])) for r in strict}
    extras = []
    with ZipFile(archive) as z,z.open("tle2019.txt") as f:
        for n,line in enumerate(f,1):
            if n-1 in rejected:
                a,b = first,line.decode().rstrip()
                k = rejected[n-1]
                assert len(a)==len(b)==68 and a[2:7]==b[2:7]==k
                s = Satrec.twoline2rv(a,b)
                t = sat_epoch_datetime(s).timestamp()
                assert s.satnum==int(k) and np.isfinite([t,s.bstar,s.ecco,s.no_kozai]).all()
                extras.append(dict(id=k,epoch=t,one=a,two=b,duplicate=int((k,t) in existing)))
            if n in rejected:
                first = line.decode().rstrip()
    assert len(extras)==len(rejected)
    save_csv(dest/"extra.csv",extras)
    window = dest/"window.csv"
    save_csv(window,[{c:r[c] for c in ("id","epoch","one","two")} for r in strict+extras
                     if float(r["epoch"])<START+240*DAY])
    with patch.dict(tr.EVENTS,{MICRO:("2019-006","MICROSAT-R DEB",START)}),patch.object(tr,"root",lambda _:dest):
        tr.build(MICRO,members,[window],dict(start=START,end=START+240*DAY))
    rows = []
    baseline = {(r["id"],r["horizon"]):r for r in load(SOURCE/"eligibility.csv")}
    for r in load(dest/"eligibility.csv"):
        a = baseline[r["id"],r["horizon"]]
        rows.append(dict(id=r["id"],horizon=r["horizon"],old=a["status"],new=r["status"],
                         origin_change=int(a["origin"]!=r["origin"]),target_change=int(a["epoch"]!=r["epoch"])))
    save_csv(dest/"changes.csv",rows)
    receipt(dest/"complete.json",[dest/"inputs.json",dest/"prepared.json",*dest.glob("*.csv"),
                                   *(dest/"tracks").glob("*.npy")])
    log(f"S08b0.1 {len(extras)} short rows, {sum(r['duplicate'] for r in extras)} duplicated strict epochs.")


if __name__=="__main__":
    main()
