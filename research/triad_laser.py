"""ILRS/EDC geometric range replay. This is an external measurement, not 3D truth."""
from research.decay_laser import passes,coordinates,site,PRIOR,observed,Satrec,DAY
from research.triad_fit import ROOT,torch,np,read,lock,save_csv,FAIL,build,reconstructed
from research.triad_forecast import arc
from research.triad_periodic import candidates
from concurrent.futures import ProcessPoolExecutor


def one(job):
    pairs,h,d,k,day,month,station,tx,tof=job
    rec=arc(pairs,[d])
    [r]=build(rec)
    r.update(init=reconstructed(rec),h=h,uid=f"{k}-{day}-{h}",id=k)
    return r,rec


def main():
    torch.set_num_threads(1)
    sites=coordinates()
    jobs=[]
    for k,pairs in read(PRIOR/"ande.json").items():
        track={observed(Satrec.twoline2rv(*p))[0]:p for p in pairs}
        for month in ("200908","200909","200912"):
            for day,(station,tx,tof) in passes(k,sites,month).items():
                target=tx+tof/2
                for h,tol in ((1,.25),(3,.5),(7,.5),(30,1)):
                    origin=min(track,key=lambda t:abs(t-target+h*DAY))
                    if abs(origin-target+h*DAY)>tol*DAY:
                        continue
                    times=sorted(t for t in track if origin-14*DAY<=t<=origin)
                    if len(times)>=3 and origin-times[0]>=7*DAY:
                        jobs.append(([track[t] for t in times],h,(target-origin)/DAY,k,day,month,station,tx,tof))
    with ProcessPoolExecutor(4) as pool:
        data=list(pool.map(one,jobs,chunksize=5))
    pred=candidates([r for r,_ in data],{r["uid"]:rec for r,rec in data})
    lock(ROOT/"laser-issued.json",pred)
    scores=[]
    methods=("sgp4","independent","periodic","numerical","hybrid","blend")
    for r,(_,h,d,k,day,month,station,tx,tof) in zip(pred,jobs):
        a,b=site(sites[station],tx),site(sites[station],tx+tof)
        def err(p):
            return FAIL if p is None else abs((np.linalg.norm(a-p)+np.linalg.norm(b-p))/2-299792.458*tof/2)
        scores.append(dict(id=k,h=h,day=day,station=station,**{m:err(r[m]) for m in methods}))
    save_csv(ROOT/"laser.csv",scores)
    for h in (1,3,7,30):
        a=np.array([[r[m] for m in methods] for r in scores if r["h"]==h])
        print(h,len(a),np.median(a,axis=0).round(3),a.mean(0).round(3))


if __name__=="__main__":
    main()
