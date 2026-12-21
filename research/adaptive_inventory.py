"""Fresh annual archives. One first annual origin per object, split by launch."""
from research import prop_arcs as source
from research.prop_arcs import RAW,Path,read,lock,ProcessPoolExecutor,csv
from unittest.mock import patch
ROOT=Path("results/adaptive-v1")
YEARS=(2020,2011,2012,2013,2014,2015,2016,2017,2006,2005)


def members():
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        cat={r["NORAD_CAT_ID"]:r for r in csv.DictReader(f)}
    used={cat[r["id"]]["INTLDES"][:8] for folder in ("triad-v1","triad-low-v1","prop-v1","storm-v1","delft-v1")
          for path in (ROOT.parent/folder).glob("arcs-*.json") for r in read(path)}
    blocked=set(read(ROOT.parent/"s22-v1/lock-v2/blocked.json"))
    return {k.encode():(r["INTLDES"][:8],"test") for k,r in cat.items() if len(k)==5 and k not in blocked
            and r["OBJECT_TYPE"]=="DEBRIS" and len(r["INTLDES"])>=8 and r["INTLDES"][:8] not in used}


def scan(y):
    with patch.object(source,"ROOT",ROOT),patch.object(source,"members",members):
        source.scan(y)


if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(scan,YEARS))
