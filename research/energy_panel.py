"""Freeze old methods and geometry on launch-disjoint histories before scoring."""
from research.energy_prepare import (inventory,ROOT,XYZ,YEARS,DAY,read,lock,features,history,
                                     Satrec,reference,ProcessPoolExecutor,torch,profile,digest,Path)
from research.xyz_predict import predict


def prepare(rec):
    times=rec["epochs"]
    hs=sorted(times,key=int)
    days=[(times[h]-rec["origin"])/DAY for h in hs]
    x=history(rec)
    rows=features(x,days)
    previous=predict(x,days,XYZ/"direct-full/weights.json")
    sat=Satrec.twoline2rv(*rec["tle"][-1])
    for h,r,z in zip(hs,rows,previous):
        ref,code=reference(sat,times[h])
        r.update(id=rec["id"],h=int(h),year=rec["year"],cloud=rec["cloud"],epoch=times[h],
                 sgp4=None if code else ref[:3].tolist(),direct=z["direct"],unified=z["unified"])
    return rows


if __name__=="__main__":
    torch.set_num_threads(1)
    rows=sorted(inventory(ROOT,YEARS,"external"),key=lambda r:r["origin"])
    assert all("labels" not in r for r in rows)
    files=[Path(__file__),XYZ/"direct-full/weights.json",ROOT/"members.json",
           *[ROOT/f"inputs-{y}.json" for y in YEARS]]
    lock(ROOT/"panel.json",{str(f):digest(f) for f in files})
    for block in sorted({(int(r["origin"]//DAY)-i)//15 for r in rows for i in range(1,16)}):
        profile(block*15)
    with ProcessPoolExecutor(3) as pool:
        data=[r for group in pool.map(prepare,rows,chunksize=5) for r in group]
    lock(ROOT/"external-inputs.json",data)
    print(len(data))
