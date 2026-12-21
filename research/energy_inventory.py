"""Historical debris screen by launch, including debris decayed before 2021."""
import csv,re
from research.xyz_inventory import RAW,PRIOR,ROOT as XYZ,OLD,FULL,read,lock,Path,scan,rank

ROOT=XYZ.parent/"energy-v2"


def candidates():
    blocked=set(read(Path("data/clean/index.json")))|set(read(Path("results/s22-v1/lock-v2/blocked.json")))
    groups=set()
    for file in Path("results").glob("**/members.csv"):
        with file.open(encoding="utf-8-sig") as f:
            blocked.update(r.get("id") or r.get("NORAD_CAT_ID") for r in csv.DictReader(f))
    for path in [FULL/"split.json",OLD.parent/"transfer-v3/inputs.json",OLD.parent/"transfer-v3/confirmation/inputs.json",
                 OLD/"inputs-2025.json",*PRIOR.glob("*inputs*.json"),*XYZ.glob("inputs-*.json")]:
        for r in read(path):
            blocked.add(r["id"])
            groups.add(r.get("cloud"))
    for path in [*Path("research").glob("*.py"),Path("TASKS.md")]:
        groups.update(re.findall(r"\d{4}-\d{3}",path.read_text(errors="ignore")))
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        cat={r["NORAD_CAT_ID"]:r for r in csv.DictReader(f)}
    groups.update(r["INTLDES"][:8] for k,r in cat.items() if k in blocked)
    result={}
    for k,r in cat.items():
        g=r["INTLDES"][:8]
        if g in groups or not re.fullmatch(r"\d{4}-\d{3}",g) or len(k)!=5 or r["OBJECT_TYPE"]!="DEBRIS":
            continue
        if r["LAUNCH"]>"2019-12-31" or (r["DECAY"] and r["DECAY"]<"2007"):
            continue
        result[k]=[g,["external","validation","train","train"][rank(g)%4]]
    return result


if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    path=ROOT/"members.json"
    if not path.exists():
        lock(path,candidates())
    ids=read(path)
    print(len(ids),len(set(v[0] for v in ids.values())),flush=True)
    for year in (2019,2018,2010,2009,2008,2007):
        if not (ROOT/f"labels-{year}.json").exists():
            scan(year,ids,ROOT,True)
