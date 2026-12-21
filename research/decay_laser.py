"""Independent 2009 ILRS/EDC range replay on ANDE, one point per day and target."""
from datetime import datetime,timezone
from research.xyz_laser import coordinates,site,PRIOR,EDC,Satrec,observed,transform,DAY,reference
from research.decay_fit import ROOT,torch,np,read,lock,digest,features,predict,FAIL,save_csv


def passes(k,sites,month):
    name="andep" if k=="35693" else "andec"
    records={}
    for block in (EDC/(name+"."+month)).read_text().split("99999\n")[1:]:
        head,*points=block.strip().splitlines()
        assert head[:7]==("0903805" if k=="35693" else "0903806")
        day,station=int(head[9:12]),head[12:16]
        if station not in sites or day in records:
            continue
        line=points[len(points)//2]
        assert len(line)==54
        tx=datetime(2009,1,1,tzinfo=timezone.utc).timestamp()+(day-1)*DAY+int(line[:12])*1.e-7
        records[day]=(station,tx,int(line[12:24])*1.e-12)
    return records


def main(month):
    torch.set_num_threads(1)
    sites=coordinates()
    stem="laser" if month=="200909" else "laser-"+month
    arm=read(ROOT/"choice.json")["arm"]
    files=[EDC/f for f in ("andec."+month,"andep."+month,"ilrsa.snx.gz")]
    lock(ROOT/(stem+"-sources.json"),{str(p):digest(p) for p in files})
    rows=[]
    geometry=[]
    for k,pairs in read(PRIOR/"ande.json").items():
        sats=[Satrec.twoline2rv(*p) for p in pairs]
        track={observed(s)[0]:s for s in sats}
        for day,(station,tx,tof) in passes(k,sites,month).items():
            target=tx+tof/2
            for h,tol in ((7,.5),(30,1)):
                origin=min(track,key=lambda t:abs(t-target+h*DAY))
                if abs(origin-target+h*DAY)>tol*DAY:
                    continue
                times=sorted(t for t in track if origin-14*DAY<=t<=origin)
                if len(times)<3 or origin-times[0]<7*DAY:
                    continue
                x=transform([observed(track[t]) for t in times])[:,:7]
                row=features(x,[(target-origin)/DAY])[0]
                ref,code=reference(track[origin],target)
                rows.append(dict(row,id=k,day=day,h=h,station=station,sgp4=None if code else ref[:3].tolist()))
                geometry.append((site(sites[station],tx),site(sites[station],tx+tof),299792.458*tof/2))
    scores=[]
    for r,(a,b,y),p,q in zip(rows,geometry,predict(rows,arm),predict(rows,"control")):
        def err(pos):
            return FAIL if pos is None else abs((np.linalg.norm(a-pos)+np.linalg.norm(b-pos))/2-y)
        scores.append(dict(id=r["id"],day=r["day"],station=r["station"],h=r["h"],selected=err(p),
                           control=err(q),sgp4=err(r["sgp4"])))
    lock(ROOT/(stem+".json"),scores)
    save_csv(ROOT/(stem+".csv"),scores)
    for h in (7,30):
        for m in ("selected","control","sgp4"):
            vals=[r[m] for r in scores if r["h"]==h]
            if vals:
                print(h,m,len(vals),np.median(vals),np.mean(vals))
            else:
                print(h,m,'no eligible measurements')


if __name__=="__main__":
    for month in ("200908","200909","200912"):
        print(month,flush=True)
        main(month)
