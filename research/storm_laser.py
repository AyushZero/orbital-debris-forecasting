from research.prop_laser import (passes,site,coordinates,one,range_error,EDC,ROOT as OLD,read,lock,torch,DAY,digest,observed,Satrec,ProcessPoolExecutor)
from research.storm_inventory import ROOT

def laser_jobs():
    torch.set_num_threads(1)
    sites=coordinates()
    jobs=[]
    files=[EDC/"ilrsa.snx.gz",*EDC.glob("andec.20100[4-8]"),OLD/"spheres.json"]
    lock(ROOT/"range-inputs.json",{str(p):digest(p) for p in files})
    for k,pairs in read(OLD/"spheres.json").items():
        if k!="35694": continue
        track={observed(Satrec.twoline2rv(*p))[0]:p for p in pairs}
        for month in ("201004","201005","201006","201007","201008"):
            for day,station,tx,tof in passes(k,sites,month):
                target=tx+tof/2
                for h,tol in ((1,.25),(3,.5),(7,.5),(30,1)):
                    origin=min(track,key=lambda t:abs(t-target+h*DAY))
                    if abs(origin-target+h*DAY)>tol*DAY:
                        continue
                    times=sorted(t for t in track if origin-14*DAY<=t<=origin)
                    if len(times)>=3 and origin-times[0]>=7*DAY:
                        jobs.append(([track[t] for t in times],(target-origin)/DAY,h,k,day,station,tx,tof))
    print(len(jobs),flush=True)

    return jobs

if __name__=="__main__":
    jobs=laser_jobs()
    with ProcessPoolExecutor(4) as pool:
        lock(ROOT/"laser.json",list(pool.map(one,jobs,chunksize=4)))

