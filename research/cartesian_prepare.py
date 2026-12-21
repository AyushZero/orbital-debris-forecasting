"""Build gravity-only histories. Labels for external launches stay separate."""
from research.cartesian_inventory import ROOT,OLD,read,lock,DAY
from research.dynamic_gravity import aligned
from research.orbit_transfer import observed,Satrec,transform,reference
from research.arc_motion import atomic,np
from concurrent.futures import ProcessPoolExecutor
from collections import Counter


def build(r):
    path=ROOT/"cache"/(str(r["year"])+"-"+r["id"]+".json")
    if path.exists():
        return read(path)
    sats=[Satrec.twoline2rv(*s) for s in r["tle"]]
    x=transform([observed(s) for s in sats])[:,:7]
    assert x[-1,0]==r["origin"]
    hs=sorted(r["epochs"],key=int)
    days=[(r["epochs"][h]-r["origin"])/DAY for h in hs]
    hist,states=aligned(x,days)
    rows=[]
    for h,d,(p,u) in zip(hs,days,states):
        ref,code=reference(sats[-1],r["epochs"][h])
        row=dict(**hist,id=r["id"],h=int(h),days=d,cloud=r["cloud"],per=r["per"],year=r["year"],
                 split=r["split"],sgp4=None if code else ref[:3].tolist(),p=p,u=u)
        if r["split"]=="train":
            y=observed(Satrec.twoline2rv(*r["labels"][h]))
            assert y[0]==r["epochs"][h]
            row["truth"]=(transform([y])[0,1:4]/1000).tolist()
        rows.append(row)
    atomic(path,rows)
    return rows


if __name__=="__main__":
    (ROOT/"cache").mkdir(exist_ok=True)
    data=[]
    seen=set()
    for year in (2025,2023,2021):
        labels=read(ROOT/f"labels-{year}.json") if year!=2025 else {}
        for r in read(ROOT/f"inputs-{year}.json"):
            if r["split"]=="train":
                r["labels"]=labels[r["id"]]
            elif r["id"] in seen:
                continue
            seen.add(r["id"])
            data.append(r)
    assert not {r["cloud"] for r in data if r["split"]=="train"}&{r["cloud"] for r in data if r["split"]=="external"}
    data.sort(key=lambda r:r["split"]!="train")
    print(Counter((r["year"],r["split"]) for r in data),flush=True)
    with ProcessPoolExecutor(4) as pool:
        for split in ("train","external"):
            rows=[s for batch in pool.map(build,[r for r in data if r["split"]==split],chunksize=3) for s in batch]
            lock(ROOT/(split+".json"),rows)
            print(split,len(rows),flush=True)
