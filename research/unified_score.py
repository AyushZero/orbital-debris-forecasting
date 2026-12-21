"""Independent range replay and aggregate event statistics."""
from research.storm_laser import laser_jobs,coordinates,site,range_error
from research.unified_ode import encode,inputs,predict,tensor,np,json
from research.unified_env import ROOT
from debris.prepare import transform
import csv


def laser():
    pairs_and_jobs=laser_jobs()
    previous=json.loads((ROOT.parent/"storm-v1/laser-issued.json").read_text())
    samples=[]
    for job,ref in zip(pairs_and_jobs,previous,strict=True):
        pairs,d,h,k,day,station,tx,tof=job
        assert ref["uid"]==f"{k}-{day}-{h}"
        if h==30 or ref["per"]>=300:
            continue
        x,s=encode(pairs,d)
        samples.append(dict(x=x,state=s,pair=pairs[-1],h=h,station=station,tx=tx,tof=tof,sgp=ref["sgp4"]))
    x,s=inputs(samples)
    pts=predict(tensor(x),tensor(s),json.loads((ROOT/"combined.json").read_text()))
    xyz=transform([(r["tx"]+r["tof"]/2,*p,0,0,0,0) for r,p in zip(samples,pts.tolist())])[:,1:4]/1000
    sites=coordinates()
    with (ROOT/"laser.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["h","sgp4","unified"])
        for r,p in zip(samples,xyz):
            station=sites[r["station"]]
            a,b=site(station,r["tx"]),site(station,r["tx"]+r["tof"])
            w.writerow([r["h"],*[range_error(q,a,b,r["tof"]) for q in (r["sgp"],p)]])


def summarize():
    with (ROOT/"scores.csv").open() as f:
        rows=list(csv.DictReader(f))
    with (ROOT/"laser.csv").open() as f:
        ranges=list(csv.DictReader(f))
    sets={k:[r for r in rows if r["group"]==k] for k in sorted({r["group"] for r in rows})}
    sets.update(original=[r for r in rows if not r["group"][0].isdigit()],
                extra=[r for r in rows if r["group"][0].isdigit()],laser=ranges)
    with (ROOT/"summary.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["group","days","count","model","median_km","mean_km","p90_km","wins_vs_sgp4","failures"])
        for k,group in sets.items():
            for h in ("1","3","7"):
                g=[r for r in group if r["h"]==h]
                if not g:
                    continue
                for m in ("sgp4","physics","unified"):
                    if m not in g[0]:
                        continue
                    a=np.array([float(r[m]) for r in g])
                    assert np.isfinite(a).all()
                    w.writerow([k,h,len(g),m,np.median(a),a.mean(),np.percentile(a,90),
                                sum(a<[float(r["sgp4"]) for r in g]),sum(a==20000)])


if __name__=="__main__":
    laser()
    summarize()
