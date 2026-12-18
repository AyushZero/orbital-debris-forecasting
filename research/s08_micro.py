"""New 2019 event, source coverage fixed independently of forecasts."""
from pathlib import Path
from unittest.mock import patch
import csv
from research import transfer_data as tr
from research.s08_fit import ROOT,data,receipt,save_csv,log,g
from debris.prepare import utc,DAY

MICRO = "microsat_r"
SOURCE = ROOT/"micro_source"
START = utc("2019-03-27T05:40:00+00:00")


def main():
    SOURCE.mkdir(parents=True,exist_ok=True)
    sat = data.RAW/"space-track/satcat.csv"
    archive = sat.parent/"tle2019.txt.zip"
    with sat.open(encoding="utf-8-sig",newline="") as f:
        members = {r["NORAD_CAT_ID"]:r["DECAY"] for r in csv.DictReader(f)
                   if r["INTLDES"].startswith("2019-006") and r["SATNAME"]=="MICROSAT-R DEB"
                   and r["OBJECT_TYPE"]=="DEBRIS"}
    assert len(members)==129
    receipt(SOURCE/"inputs.json",[Path(__file__),Path("S08B_PROTOCOL.md"),sat,archive,Path(tr.__file__),
                                  Path("debris/prepare.py"),Path("debris/run.py")])
    if (SOURCE/"complete.json").exists():
        g.verify(SOURCE/"complete.json")
        return
    raw = tr.extract(archive,members,SOURCE)
    window = SOURCE/"window.csv"
    with raw.open(newline="") as f:
        save_csv(window,[r for r in csv.DictReader(f) if float(r["epoch"])<START+240*DAY])
    with patch.dict(tr.EVENTS,{MICRO:("2019-006","MICROSAT-R DEB",START)}),patch.object(tr,"root",lambda _:SOURCE):
        tr.build(MICRO,members,[window],dict(start=START,end=START+240*DAY))
    receipt(SOURCE/"complete.json",[SOURCE/"inputs.json",SOURCE/"prepared.json",*SOURCE.glob("*.csv"),
                                     *(SOURCE/"tracks").glob("*.npy")])
    log(f"S08b0 MICROSAT-R {len(members)} SATCAT members, {len(list((SOURCE/'tracks').glob('*.npy')))} tracks.")


if __name__=="__main__":
    main()
