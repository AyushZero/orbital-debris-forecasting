"""Independent low-altitude two-way ranging check. One central point per target per day."""
import gzip
from datetime import datetime,timezone
from pathlib import Path
from research.xyz_predict import predict as forecast,read,PRIOR,ROOT,lock,torch,np,DAY
from research.transfer_slr import site,Satrec,reference,observed,transform
from research.full_train import digest

EDC=Path("data/raw/ande")


def coordinates():
    sites={}
    for line in gzip.open(EDC/"ilrsa.snx.gz","rt"):
        f=line.split()
        if len(f)>9 and f[1] in ("STAX","STAY","STAZ"):
            sites.setdefault(f[2],{})[f[1][-1]]=float(f[8])
    return {k:np.array([r[c] for c in "XYZ"]) for k,r in sites.items()}


def passes(k,coords):
    name="andep" if k=="35693" else "andec"
    records={}
    for block in (EDC/(name+".200910")).read_text().split("99999\n")[1:]:
        head,*points=block.strip().splitlines()
        assert head[:7]==("0903805" if k=="35693" else "0903806")
        day=int(head[9:12])
        station=head[12:16]
        if station not in coords or day in records:
            continue
        line=points[len(points)//2]
        assert len(line)==54
        t=datetime(2009,1,1,tzinfo=timezone.utc).timestamp()+(day-1)*DAY+int(line[:12])*1.e-7
        records[day]=(station,t,int(line[12:24])*1.e-12)
    return records


def run():
    torch.set_num_threads(1)
    methods=["unified","direct","prior_xyz","sgp4"]
    sites=coordinates()
    labels={}
    preds=[]
    for k,pairs in read(PRIOR/"ande.json").items():
        sats=[Satrec.twoline2rv(*pair) for pair in pairs]
        track={observed(s)[0]:s for s in sats}
        records=passes(k,sites)
        for day,(station,tx,tof) in records.items():
            target=tx+tof/2
            labels[k,day]=(site(sites[station],tx),site(sites[station],tx+tof),299792.458*tof/2)
            for h,tol in ((7,.5),(30,1)):
                origin=min(track,key=lambda t:abs(t-target+h*DAY))
                if abs(origin-target+h*DAY)>tol*DAY:
                    continue
                times=sorted(t for t in track if origin-14*DAY<=t<=origin)
                if len(times)<3 or origin-times[0]<7*DAY:
                    continue
                sat=track[origin]
                x=transform([observed(track[t]) for t in times])[:,:7]
                d=(target-origin)/DAY
                [pred]=forecast(x,[d])
                z,code=reference(sat,target)
                per=sat.radiusearthkm*(sat.a*(1-sat.ecco)-1)
                preds.append(dict(id=k,day=day,h=h,origin=origin,station=station,per=per,**pred,
                                  sgp4=z[:3].tolist() if not code else None))
        print(k,len(records),len(preds),flush=True)
    lock(ROOT/"ande-predictions.json",preds)
    lock(ROOT/"ande-sources.json",{p.name:digest(p) for p in EDC.iterdir()})
    scores=[]
    for r in preds:
        a,b,measured=labels[r["id"],r["day"]]
        def err(y):
            return None if y is None else abs((np.linalg.norm(a-y)+np.linalg.norm(b-y))/2-measured)
        scores.append(dict(id=r["id"],day=r["day"],h=r["h"],**{m:err(r[m]) for m in methods}))
    lock(ROOT/"ande-errors.json",scores)
    print("perigee",np.percentile([r["per"] for r in preds],[0,50,100]))
    for h in (7,30):
        sub=[r for r in scores if r["h"]==h]
        for m in methods:
            a=[r[m] for r in sub if r[m] is not None]
            print(h,m,len(a),len(sub),np.median(a),np.mean(a),max(a))


if __name__=="__main__":
    run()
