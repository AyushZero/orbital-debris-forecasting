"""Reserve a distinct 2024 event and fresh early-cloud objects without ranking outcomes."""
import csv
from pathlib import Path
from unittest.mock import patch
from research import transfer_data as tr
from research.s04g_freeze import selection as old_selection
from research.s07_crossfit import ROOT, data, load, save_csv, rank, read, log
from research.s04g_state import receipt
from debris.prepare import utc,DAY,atomic

DEST = ROOT/"reserve"
EVENT = "cz6a2024"
START = utc("2024-08-06T17:15:00+00:00")


def main():
    DEST.mkdir(parents=True,exist_ok=True)
    raw = data.RAW/"space-track"
    source = raw/"tle2024.txt.zip"
    catalog = raw/"satcat.csv"
    with catalog.open(encoding="utf-8-sig",newline="") as f:
        members = {r["NORAD_CAT_ID"]:r["DECAY"] for r in csv.DictReader(f)
                   if r["INTLDES"].startswith("2024-140") and r["SATNAME"]=="CZ-6A DEB"
                   and r["OBJECT_TYPE"]=="DEBRIS"}
    assert len(members)==705
    previous,_,files = old_selection()
    assert {r["id"] for r in previous}=={r["id"] for r in load(Path("results/s04g-v1/choices.csv"))}
    receipt(DEST/"inputs.json",[Path(__file__),Path(tr.__file__),source,catalog,*files,
            Path("research/s04g_freeze.py"),Path("results/s04g-v1/choices.csv")])
    extracted = tr.extract(source,members,DEST)
    cut = DEST/"window.csv"
    if not cut.exists():
        with extracted.open(newline="") as f:
            rows = [r for r in csv.DictReader(f) if float(r["epoch"])<START+120*DAY]
        save_csv(cut,rows)
    if not (DEST/"prepared.json").exists():
        with patch.dict(tr.EVENTS,{EVENT:("2024-140","CZ-6A DEB",START)}),patch.object(tr,"root",lambda _:DEST):
            tr.build(EVENT,members,[cut],dict(start=START,end=START+120*DAY))
    # Reconstruct the same exclusions used in S04g and extend the hash order.
    from research.s04g_freeze import g,OLD
    blocked = {r["id"] for p in (g.ROOT/"selection.csv",OLD/"test.csv",
               Path("results/sgp4-hybrid-v1/area-matched.csv")) for r in load(p)}
    for p in files:
        if p.name=="manifest.json":
            m = read(p)
            for key in ("train","test","ids"):
                blocked.update(m.get(key,[]))
            for group in m.get("groups",{}).values():
                blocked.update(group)
    blocked.update(r["id"] for r in previous)
    selected,flow = [],[]
    for cloud in (*data.EARLY,EVENT):
        if cloud==EVENT:
            parent = [r for r in load(DEST/"eligibility.csv") if r["horizon"]=="30"]
            available = [r for r in parent if r["status"]=="eligible" and float(r["origin"])+31*DAY<START+120*DAY]
            count = 48
        else:
            parent = [r for r in load(data.REF/"events-30d.csv") if r["cloud"]==cloud]
            available = [r for r in parent if r["status"]=="ok"]
            count = 24
        pool = sorted((r for r in available if r["id"] not in blocked),key=lambda r:rank(r["id"]))
        assert len(pool)>=count
        flow.append(dict(cloud=cloud,parent=len(parent),matched=len(available),available=len(pool),n=count))
        for r in pool[:count]:
            selected.append(dict(cloud=cloud,id=r["id"],origin=r["origin"],epoch=r["epoch"]))
    assert len({r["id"] for r in selected})==120
    save_csv(DEST/"selected.csv",selected)
    save_csv(DEST/"flow.csv",flow)
    receipt(DEST/"complete.json",[DEST/"inputs.json",DEST/"prepared.json",*DEST.glob("*.csv"),
                                  *(DEST/"tracks").glob("*.npy")])
    log("S07b0 sealed 72 early and 48 CZ-6A 2024 objects. No outcomes scored.")


if __name__=="__main__":
    main()
