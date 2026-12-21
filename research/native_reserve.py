"""Reserve previously unused launches, without scoring them."""
from research.adaptive_inventory import source, members, ROOT as OLD, read, patch, ProcessPoolExecutor
from collections import Counter

ROOT=OLD.parent/"transfer-v1"
YEARS=(2007,2008,2009,2010,2018,2019,2021,2022,2023,2024,2025)


def candidates():
    used={r["event"] for path in OLD.rglob("arcs-*.json") for r in read(path)}
    return {k:v for k,v in members().items() if v[0] not in used}


def scan(year):
    with patch.object(source,"ROOT",ROOT),patch.object(source,"members",candidates):
        source.scan(year)


if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(scan,YEARS))
    print(Counter(r["event"] for path in ROOT.glob("arcs-*.json") for r in read(path)
                  if set(r["targets"]) & {"1","3","7"}))
