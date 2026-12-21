"""Replay previously scored laser epochs on research satellites. Ranges only."""
import csv
from research.coupled_champ import passes,site,coordinates,range_error,START,transform,Satrec
from research.storm_laser import laser_jobs
from research.native_ode import ROOT,torch,json,np,build,controls,propagate,R
from research.native_forces import perturb


def jobs(sites):
    pairs=json.loads((ROOT.parent/"coupled-v1/champ.json").read_text())
    track={START+(float(p[0][20:32])-1)*86400:p for p in pairs}
    for day,station,tx,tof in passes(sites):
        for h,tol in ((1,.25),(3,.5),(7,.5)):
            t=tx+tof/2
            origin=min(track,key=lambda u:abs(u-t+h*86400))
            d=(t-origin)/86400
            ts=sorted(u for u in track if origin-14*86400<=u<=origin)
            if abs(d-h)<=tol and len(ts)>=3 and origin-ts[0]>=7*86400:
                yield [track[u] for u in ts],d,h,"26405",day,station,tx,tof
    for job in laser_jobs():
        if job[2]!=30:
            yield job


def main():
    torch.set_num_threads(1)
    sites=coordinates()
    jobs0=list(jobs(sites))
    x,s=build([j[0] for j in jobs0])
    per=R*(s[:,6]*(1-s[:,2])-1)
    mask=(per>=155)&(per<300)
    group=[j for j,keep in zip(jobs0,mask) if keep]
    x,s=x[mask],s[mask]
    d=s.new_tensor([j[1] for j in group])
    u=controls(x,json.loads((ROOT/"combined.json").read_text()))
    p,_,ok=propagate(s,d,u)[1:]
    pe,_,oke=perturb(s,d,u,[j[0][-1] for j in group])
    def frame(pts,valid):
        xyz=transform([(tx+tof/2,*v,0,0,0,0) for (*_,tx,tof),v in zip(group,pts)])[:,1:4]/1000
        return [v if good else None for v,good in zip(xyz,valid)]
    sgp=[]
    for hist,horizon,*_ in group:
        sat=Satrec.twoline2rv(*hist[-1])
        err,r,_=sat.sgp4(sat.jdsatepoch,sat.jdsatepochF+horizon)
        sgp.append(None if err else r)
    estimates=dict(sgp4=frame([v or (1,1,1) for v in sgp],[v is not None for v in sgp]),
                   neural=frame(p.tolist(),ok),extended=frame(pe.tolist(),oke))
    scores=[]
    for i,(_,_,h,k,day,station,tx,tof) in enumerate(group):
        a,b=site(sites[station],tx),site(sites[station],tx+tof)
        scores.append(dict(id=k,h=h,day=day,**{m:range_error(v[i],a,b,tof) for m,v in estimates.items()}))
    with (ROOT/"laser.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=scores[0])
        writer.writeheader()
        writer.writerows(scores)
    for k in ("26405","35694"):
        for h in (1,3,7):
            a=np.array([[r[m] for m in estimates] for r in scores if r["id"]==k and r["h"]==h])
            print(k,h,len(a),np.median(a,0).round(3),a.mean(0).round(3),sum(a[:,1]<a[:,0]))


if __name__=="__main__":
    main()
