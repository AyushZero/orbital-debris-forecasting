"""Freeze positions before reading later TLEs. Combine both parents of the 2009 collision."""
from research.storm_fit import ARMS,ROOT,H,candidates,read,lock,np,torch,save_csv,error
from research.storm_features import prepare,targets,A,OLD,DELFT
from research.storm_inventory import YEARS,members,Path
from research.storm_laser import laser_jobs,coordinates,site,range_error
from research.triad_forecast import arc
from research.triad_fit import reconstructed,digest

METHODS=("sgp4",*("delft_"+m for m in ARMS),*ARMS)


def issue(rows,arcs):
    assert all("truth" not in r for r in rows)
    models=read(ROOT/"models.json")
    prepare(rows,arcs)
    for m in ARMS:
        candidates(rows,m,models[m]["params"])
        for r in rows:
            prefix=models[m]["choice"][str(r["h"])]
            r[m]=r[prefix+m]
    return [{k:r[k] for k in ("uid","id","event","per","h",*METHODS)} for r in rows]


def report(scores,name):
    save_csv(ROOT/(name+".csv"),scores)
    print(name,METHODS,flush=True)
    for h in H:
        group=[r for r in scores if r["h"]==h and r["per"]<300]
        if not group:
            continue
        arr=np.array([[r[m] for m in METHODS] for r in group])
        print(h,len(arr),np.median(arr,0).round(2),"wins",(arr<arr[:,:1]).sum(0),flush=True)


def main():
    torch.set_num_threads(1)
    allowed=members()
    arcs={r["uid"]:r for y in YEARS for r in read(ROOT/f"arcs-{y}.json")}
    assert all(allowed[r["id"].encode()]==(r["event"],"test") for r in arcs.values())
    files=[*Path("research").glob("storm_*.py"),ROOT/"models.json",DELFT/"models.json",DELFT/"density.json",
           A/"periodic.json",A/"survival-net.json",OLD/"hybrid.json",OLD/"epoch-independent.json",
           OLD/"epoch-numerical.json",ROOT/"laser.json",*ROOT.glob("geometry-*.json"),*ROOT.glob("arcs-*.json")]
    lock(ROOT/"freeze.json",dict(primary="hybrid",files={str(f):digest(f) for f in files}))
    rows=[]
    for y in YEARS:
        for r in read(ROOT/f"geometry-{y}.json"):
            rec=arcs[r["uid"]]
            rows.append(dict(r,pair=rec["tle"][-1],init=reconstructed(rec),source=ROOT.name))
    out=issue(rows,arcs)
    lock(ROOT/"issued.json",out)
    jobs=laser_jobs()
    laser=read(ROOT/"laser.json")
    histories={}
    for r,(pairs,d,h,k,day,*_) in zip(laser,jobs,strict=True):
        assert r["uid"]==f"{k}-{day}-{h}" and r["pair"]==pairs[-1]
        histories[r["uid"]]=arc(pairs,[d])
    checks=issue(laser,histories)
    lock(ROOT/"laser-issued.json",checks)
    scores=[]
    for r,o in zip(targets(rows),out,strict=True):
        assert (r["uid"],r["h"])==(o["uid"],o["h"])
        scores.append(dict(o,**{m:error(o[m],r["truth"]) for m in METHODS}))
    report(scores,"test")
    report([r for r in scores if r["event"] in ("1997-051","1993-036")],"collision")
    sites=coordinates()
    ranges=[]
    for o,(*_,station,tx,tof) in zip(checks,jobs,strict=True):
        a,b=site(sites[station],tx),site(sites[station],tx+tof)
        ranges.append(dict(o,**{m:range_error(o[m],a,b,tof) for m in METHODS}))
    report(ranges,"ranges")


if __name__=="__main__":
    main()
