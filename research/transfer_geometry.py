"""Geometry and reference forecasts from prefix states only."""
from concurrent.futures import ProcessPoolExecutor
from research.transfer_inventory import ROOT,Satrec,DAY,lock
from research.orbit_transfer import observed,transform,reference
from research.arc_axis import aligned,read,torch
from research.leo_forecast import check_orbit


def one(r):
    sats=[Satrec.twoline2rv(*s) for s in r["tle"]]
    x=transform([observed(s) for s in sats])[:,:7]
    check_orbit(x)
    assert x[-1,0]==r["origin"]
    hs=sorted(r["epochs"],key=int)
    days=[(r["epochs"][h]-r["origin"])/DAY for h in hs]
    hist,states=aligned(x,days)
    rows=[]
    for h,d,(p,u) in zip(hs,days,states):
        y,code=reference(sats[-1],r["epochs"][h])
        rows.append(dict(**hist,id=r["id"],cloud=r["cloud"],days=d,h=int(h),p=p,u=u,
                         sgp4=y[:3].tolist() if not code else None))
    return rows


if __name__=="__main__":
    torch.set_num_threads(1)
    with ProcessPoolExecutor(4) as pool:
        data=[s for rows in pool.map(one,read(ROOT/"inputs.json")) for s in rows]
    lock(ROOT/"geometry.json",data)
    print(len(data))
