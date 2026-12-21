"""Previously studied launch, distinct from training. One sub-300 km arc per fragment."""
from research import prop_arcs as ar
from research.prop_prepare import build,profile,observed,Satrec,DAY,torch,ProcessPoolExecutor


def members(y):
    blocked=set(ar.read(ar.ROOT.parent/"s22-v1/lock-v2/blocked.json"))
    with (ar.RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        return {r["NORAD_CAT_ID"].encode():("2006-026","test") for r in ar.csv.DictReader(f)
                if r["INTLDES"][:8]=="2006-026" and r["SATNAME"]=="COSMOS 2421 DEB"
                and r["NORAD_CAT_ID"] not in blocked}


if __name__=="__main__":
    from unittest.mock import patch
    with patch.object(ar,"members",lambda:members(2008)):
        ar.scan(2008)
    data=sorted([r for r in ar.read(ar.ROOT/"arcs-2008.json") if r["targets"]],key=lambda r:r["day"])
    for block in sorted({(int(observed(Satrec.twoline2rv(*r["tle"][-1]))[0]//DAY)-i)//15 for r in data for i in range(1,16)}):
        profile(block*15)
    torch.set_num_threads(1)
    with ProcessPoolExecutor(4) as pool:
        table=[r for g in pool.map(build,data,chunksize=4) for r in g]
    ar.lock(ar.ROOT/"geometry-2008.json",table)
    print(len(table))
