"""Reserve additional fragments from named events, excluding all earlier triad/prop/Delft objects."""
from research.delft_inventory import RAW,Path,read,lock,csv,ProcessPoolExecutor,patch,source
ROOT=Path("results/storm-v1")
YEARS=(2022,2023,2024,2025)
CLOUDS={"IRIDIUM 33 DEB","COSMOS 2251 DEB","COSMOS 1408 DEB","CZ-6A DEB","RESURS P1 DEB","MICROSAT-R DEB"}


def members():
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        cat={r["NORAD_CAT_ID"]:r for r in csv.DictReader(f)}
    prior=[r for pattern in ("triad*/arcs-*.json","prop-v1/arcs-*.json","delft-v1/arcs-*.json")
           for file in ROOT.parent.glob(pattern) for r in read(file)]
    forbidden={cat[r["id"]]["INTLDES"][:8] for r in prior if r["split"]!="test"}
    used={r["id"] for r in prior}|set(read(ROOT.parent/"s22-v1/lock-v2/blocked.json"))
    return {k.encode():(r["INTLDES"][:8],"test") for k,r in cat.items()
            if len(k)==5 and k not in used and r["OBJECT_TYPE"]=="DEBRIS" and r["SATNAME"] in CLOUDS
            and r["INTLDES"][:8] not in forbidden}


def scan(y):
    with patch.object(source,"ROOT",ROOT),patch.object(source,"members",members):
        source.scan(y)


if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(scan,YEARS))
