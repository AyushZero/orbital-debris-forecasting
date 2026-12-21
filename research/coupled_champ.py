"""Fresh 2010 CHAMP laser ranges, one station pass per UTC day."""
import csv
from research.prop_laser import site,coordinates,range_error
from research.coupled_train import ROOT,OLD,evaluate,torch,json,np,Path
from research.coupled_ode import encode,prepare,R
from debris.prepare import transform
from sgp4.api import Satrec

START=1262304000


def passes(sites):
    seen=set()
    for file in sorted(Path("data/raw/champ").glob("champ.2010??")):
        for block in file.read_text().split("99999\n")[1:]:
            head,*points=block.strip().splitlines()
            assert head[:9]=="000390210"
            day,station=int(head[9:12]),head[12:16]
            if day in seen or station not in sites:
                continue
            line=points[len(points)//2]
            assert len(line)==54
            seen.add(day)
            yield day,station,START+(day-1)*86400+int(line[:12])*1.e-7,int(line[12:24])*1.e-12


def main():
    torch.set_num_threads(1)
    sites=coordinates()
    track={START+(float(p[0][20:32])-1)*86400:p for p in json.loads((ROOT/"champ.json").read_text())}
    rows,pairs=[],[]
    for day,station,tx,tof in passes(sites):
        for h,tol in ((1,.25),(3,.5),(7,.5)):
            t=tx+tof/2
            origin=min(track,key=lambda u:abs(u-t+h*86400))
            d=(t-origin)/86400
            ts=sorted(u for u in track if origin-14*86400<=u<=origin)
            if abs(d-h)>tol or len(ts)<3 or origin-ts[0]<7*86400:
                continue
            prefix=[track[u] for u in ts]
            x,s=encode(prefix,d)
            if not 155<=s[7]*(1-s[2])-R<300:
                continue
            rows.append(dict(x=x,state=s,pair=prefix[-1],h=h,d=d,day=day,station=station,tx=tx,tof=tof))
            pairs.append(prefix)
    print(len(rows),flush=True)
    points=evaluate(*prepare(rows,pairs),*[json.loads((p/"combined.json").read_text()) for p in (OLD,ROOT)])
    def frame(pts):
        return transform([(r["tx"]+r["tof"]/2,*p,0,0,0,0) for r,p in zip(rows,pts)])[:,1:4]/1000
    estimates={k:frame(v.tolist()) for k,v in points.items()}
    sgp=[]
    for r in rows:
        sat=Satrec.twoline2rv(*r["pair"])
        err,p,_=sat.sgp4(sat.jdsatepoch,sat.jdsatepochF+r["d"])
        sgp.append(None if err else p)
    estimates["sgp4"]=[p if q is not None else None for p,q in zip(frame([p or (1,1,1) for p in sgp]),sgp)]
    scores=[]
    for i,r in enumerate(rows):
        st=sites[r["station"]]
        a,b=site(st,r["tx"]),site(st,r["tx"]+r["tof"])
        scores.append(dict(day=r["day"],h=r["h"],**{m:range_error(v[i],a,b,r["tof"]) for m,v in estimates.items()}))
    with (ROOT/"laser.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=scores[0])
        w.writeheader()
        w.writerows(scores)


if __name__=="__main__":
    main()
