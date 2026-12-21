"""Additional windows only from launches already assigned to combined development training."""
from research.adaptive_inventory import ROOT,YEARS,RAW,read,lock,csv,patch,source,ProcessPoolExecutor
from research.unified_train import partition,collect
OUT=ROOT/"train"


def scan(job):
    y,groups=job
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        cat=list(csv.DictReader(f))
    blocked=set(read(ROOT.parent/"s22-v1/lock-v2/blocked.json"))
    ids={r["NORAD_CAT_ID"].encode():(r["INTLDES"][:8],"train") for r in cat
         if r["INTLDES"][:8] in groups and r["OBJECT_TYPE"]=="DEBRIS" and len(r["NORAD_CAT_ID"])==5
         and r["NORAD_CAT_ID"] not in blocked}
    with patch.object(source,"ROOT",OUT),patch.object(source,"members",lambda:ids):
        source.scan(y)


if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    train,_,_=partition(collect(),"combined")
    groups={r["group"] for r in train if r["group"][0].isdigit()}
    with ProcessPoolExecutor(3) as pool:
        list(pool.map(scan,[(y,groups) for y in YEARS]))
