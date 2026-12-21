"""Disjoint historical screen. Preserve every first qualifying annual arc, including missing outcomes."""
from research import prop_arcs as source
from research.prop_arcs import RAW,Path,read,lock,csv,ProcessPoolExecutor,Counter
from unittest.mock import patch

ROOT=Path("results/delft-v1")
YEARS=(2007,2008,2009,2010,2018,2019,2021,2022)


def members():
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        cat={r["NORAD_CAT_ID"]:r for r in csv.DictReader(f)}
    seen={cat[r["id"]]["INTLDES"][:8] for pattern in ("triad*/arcs-*.json","prop-v1/arcs-*.json")
          for file in ROOT.parent.glob(pattern) for r in read(file)}
    blocked=set(read(ROOT.parent/"s22-v1/lock-v2/blocked.json"))
    return {k.encode():(r["INTLDES"][:8],"test") for k,r in cat.items()
            if len(k)==5 and r["OBJECT_TYPE"]=="DEBRIS" and k not in blocked and len(r["INTLDES"])>=8
            and r["INTLDES"][:8] not in seen}


def scan(y):
    with patch.object(source,"ROOT",ROOT),patch.object(source,"members",members):
        source.scan(y)


if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(scan,YEARS))
