"""New ANDE laser comparison using public 2010 ILRS/EDC data."""
from datetime import datetime,timezone
from concurrent.futures import ProcessPoolExecutor
from research.decay_laser import coordinates,site,EDC
from research.prop_score import ROOT,read,lock,save_csv,torch,np,compare,METHODS,digest,FAIL
from research.triad_prepare import DAY,Satrec,observed,build
from research.triad_forecast import arc
from research.triad_fit import reconstructed


def passes(k,sites,month):
    path=EDC/(("andep." if k=="35693" else "andec.")+month)
    seen=set()
    for block in path.read_text().split("99999\n")[1:]:
        head,*points=block.strip().splitlines()
        assert head[:7]==("0903805" if k=="35693" else "0903806") and head[7:9]=="10"
        day,station=int(head[9:12]),head[12:16]
        if station not in sites or day in seen:
            continue
        line=points[len(points)//2]
        assert len(line)==54
        tx=datetime(2010,1,1,tzinfo=timezone.utc).timestamp()+(day-1)*DAY+int(line[:12])*1.e-7
        seen.add(day)
        yield day,station,tx,int(line[12:24])*1.e-12


def one(job):
    pairs,d,h,k,day,*_=job
    rec=arc(pairs,[d])
    [r]=build(rec)
    return dict(r,h=h,id=k,pair=pairs[-1],uid=f"{k}-{day}-{h}",init=reconstructed(rec))


def range_error(p,a,b,tof):
    if p is None:
        return FAIL
    return abs(np.linalg.norm(a-p)+np.linalg.norm(b-p)-299792.458*tof)/2


def main():
    torch.set_num_threads(1)
    sites=coordinates()
    jobs=[]
    files=[EDC/"ilrsa.snx.gz",*EDC.glob("ande?.20100?"),ROOT/"spheres.json"]
    lock(ROOT/"range-inputs.json",{str(p):digest(p) for p in files})
    for k,pairs in read(ROOT/"spheres.json").items():
        track={observed(Satrec.twoline2rv(*p))[0]:p for p in pairs}
        for month in ("201001","201002"):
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
    if (ROOT/"laser-issued.json").exists():
        out=read(ROOT/"laser-issued.json")
    else:
        with ProcessPoolExecutor(4) as pool:
            rows=list(pool.map(one,jobs,chunksize=4))
        out=compare(rows)
    assert len(out)==len(jobs)
    lock(ROOT/"laser-issued.json",out)
    scores=[]
    for r,(_,d,h,k,day,station,tx,tof) in zip(out,jobs):
        a,b=site(sites[station],tx),site(sites[station],tx+tof)
        assert r["uid"]==f"{k}-{day}-{h}"
        scores.append(dict(id=k,h=h,day=day,station=station,per=r["per"],**{m:range_error(r[m],a,b,tof) for m in METHODS}))
    save_csv(ROOT/"laser.csv",scores)
    for h in (1,3,7,30):
        a=np.array([[r[m] for m in METHODS] for r in scores if r["h"]==h])
        print(h,len(a),np.median(a,axis=0).round(2),a.mean(0).round(2))


if __name__=="__main__":
    main()
