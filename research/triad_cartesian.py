"""Three-point Cartesian derivatives on a fixed sample. Reference is local to each target TLE."""
from research.triad_fit import ROOT,YEARS,read,lock,torch,np,Satrec,DAY,build,reconstructed,save_csv
from research.triad_periodic import candidates
from research.triad_prepare import observed,transform,propagate
from research.triad_arcs import rank,ProcessPoolExecutor


def samples(r):
    h=int(r["which"])
    t=r["targets"][str(h)]
    rec=dict(r,targets={str(i):t+i/DAY for i in (-2,0,2)})
    return [dict(z,init=reconstructed(r)) for z in build(rec)]


def differentiate(x):
    a,b,c=np.array(x)
    return b,(c-a)/4,(c+a-2*b)/4


if __name__=="__main__":
    torch.set_num_threads(1)
    data=[r for y in YEARS for r in read(ROOT/f"arcs-{y}.json") if r["split"]=="test" and r["per"]<445]
    jobs=[]
    for h in ("1","7"):
        for r in sorted([r for r in data if h in r["targets"]],key=lambda r:rank(r["uid"]))[:24]:
            jobs.append(dict(r,which=h))
    with ProcessPoolExecutor(3) as pool:
        rows=[r for batch in pool.map(samples,jobs,chunksize=3) for r in batch]
    out=candidates(rows,{r["uid"]:r for r in jobs})
    labels={y:read(ROOT/f"labels-{y}.json") for y in {r["year"] for r in jobs}}
    points=[]
    for rec in jobs:
        sat=Satrec.twoline2rv(*labels[rec["year"]][rec["uid"]][rec["which"]])
        for dt in (-2,0,2):
            p,v=propagate(sat,dt/DAY)
            points.append((observed(sat)[0]+dt,*p,*v,0.))
    targets=transform(points)[:,1:4]/1000
    errors=[]
    for i,rec in enumerate(jobs):
        idx=slice(i*3,i*3+3)
        ref=differentiate(targets[idx])
        for arm in ("independent","numerical","hybrid","sgp4"):
            q=[r[arm] for r in out[idx]]
            if any(p is None for p in q):
                raise ValueError("Derivative unavailable")
            dp,dv,da=[float(np.linalg.norm(a-b)) for a,b in zip(differentiate(q),ref)]
            errors.append(dict(uid=rec["uid"],h=int(rec["which"]),arm=arm,km=dp,m_s=dv*1000,m_s2=da*1000))
    save_csv(ROOT/"cartesian.csv",errors)
    for h in (1,7):
        for arm in ("independent","numerical","hybrid","sgp4"):
            g=[r for r in errors if r["arm"]==arm and r["h"]==h]
            print(h,arm,len(g),np.median([[r["km"],r["m_s"],r["m_s2"]] for r in g],axis=0).round(4))
