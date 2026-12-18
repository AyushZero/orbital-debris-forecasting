"""Account for unusable TLE pairs without changing the original import."""
from pathlib import Path
from unittest.mock import patch
import csv
from zipfile import ZipFile
from sgp4.api import Satrec
from sgp4.conveniences import sat_epoch_datetime
from research.s08_micro import MICRO,START,ROOT,tr,data,receipt,save_csv,log,g,DAY

SOURCE = ROOT/"micro_checked"


def extract(archive,members):
    good,bad = [],[]
    starts = 0
    with ZipFile(archive) as z:
        for entry in z.infolist():
            if entry.is_dir():
                continue
            with z.open(entry) as f:
                pending = None
                for num,line in enumerate(f,1):
                    if pending is not None:
                        first = pending
                        pending = None
                        k = first[2:7].decode()
                        reason = None
                        if not line.startswith(b"2 ") or first[2:7]!=line[2:7]:
                            reason = "pair"
                        elif min(len(first.rstrip()),len(line.rstrip()))<69:
                            reason = "short"
                        if reason:
                            bad.append(dict(file=entry.filename,line=num-1,id=k,reason=reason,
                                            length1=len(first.rstrip()),length2=len(line.rstrip())))
                        else:
                            a,b = first.decode().rstrip(),line.decode().rstrip()
                            s = Satrec.twoline2rv(a,b)
                            assert str(s.satnum)==k
                            good.append(dict(id=k,epoch=sat_epoch_datetime(s).timestamp(),one=a,two=b))
                    if line.startswith(b"1 ") and line[2:7] in members:
                        starts += 1
                        pending = line
                assert pending is None
    assert len(good)+len(bad)==starts
    save_csv(SOURCE/"rejected.csv",bad)
    save_csv(SOURCE/"raw.csv",good)
    print("member starts, rejected",starts,len(bad),flush=True)
    return good


def main():
    SOURCE.mkdir(parents=True,exist_ok=True)
    sat = data.RAW/"space-track/satcat.csv"
    archive = sat.parent/"tle2019.txt.zip"
    with sat.open(encoding="utf-8-sig",newline="") as f:
        members = {r["NORAD_CAT_ID"]:r["DECAY"] for r in csv.DictReader(f)
                   if r["INTLDES"].startswith("2019-006") and r["SATNAME"]=="MICROSAT-R DEB"
                   and r["OBJECT_TYPE"]=="DEBRIS"}
    assert len(members)==129
    receipt(SOURCE/"inputs.json",[Path(__file__),Path("research/s08_micro.py"),Path("S08B_PROTOCOL.md"),
             sat,archive,Path(tr.__file__),Path("debris/prepare.py"),Path("debris/run.py")])
    if (SOURCE/"complete.json").exists():
        g.verify(SOURCE/"complete.json")
        return
    good = extract(archive,{k.encode() for k in members})
    window = SOURCE/"window.csv"
    save_csv(window,[r for r in good if r["epoch"]<START+240*DAY])
    with patch.dict(tr.EVENTS,{MICRO:("2019-006","MICROSAT-R DEB",START)}),patch.object(tr,"root",lambda _:SOURCE):
        tr.build(MICRO,members,[window],dict(start=START,end=START+240*DAY))
    receipt(SOURCE/"complete.json",[SOURCE/"inputs.json",SOURCE/"prepared.json",*SOURCE.glob("*.csv"),
                                     *(SOURCE/"tracks").glob("*.npy")])
    log(f"S08b0 MICROSAT-R {len(members)} SATCAT members, {len(list((SOURCE/'tracks').glob('*.npy')))} tracks.")


if __name__=="__main__":
    main()
