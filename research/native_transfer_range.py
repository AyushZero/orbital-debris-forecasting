"""Independent December 2009 EDC CHAMP laser range check."""
import csv, zipfile, hashlib
from sgp4.io import verify_checksum
from research.native_laser import site, coordinates, range_error, transform, Satrec
from research.native_transfer import ROOT, OLD, Path, features, predict, R, json, np, torch
from research.native_ode import controls, propagate

START=1230768000
DATA=Path("data/raw/champ/champ.200912")


def jobs(sites,data=DATA):
    track={}
    with zipfile.ZipFile("data/raw/space-track/tle2009.txt.zip") as z,z.open(z.namelist()[0]) as f:
        for line in f:
            if line.startswith(b"1 26405") and line[18:20]==b"09":
                pair=[line[:69].decode(),next(f)[:69].decode()]
                try:
                    verify_checksum(*pair)
                except ValueError:
                    continue
                if pair[1].startswith("2 26405"):
                    track[START+(float(line[20:32])-1)*86400]=pair
    seen=set()
    for block in data.read_text().split("99999\n")[1:]:
        head,*points=block.strip().splitlines()
        assert head[:9]=="000390209"
        day,station=int(head[9:12]),head[12:16]
        if day in seen or station not in sites:
            continue
        line=points[len(points)//2]
        assert len(line)==54
        seen.add(day)
        tx=START+(day-1)*86400+int(line[:12])*1.e-7
        tof=int(line[12:24])*1.e-12
        t=tx+tof/2
        for h,tol in ((1,.25),(3,.5),(7,.5)):
            origin=min(track,key=lambda u:abs(u-t+h*86400))
            d=(t-origin)/86400
            ts=sorted(u for u in track if origin-14*86400<=u<=origin)
            if abs(d-h)<=tol and len(ts)>=3 and origin-ts[0]>=7*86400:
                yield [track[u] for u in ts],d,h,"26405",day,station,tx,tof


def main(data=DATA,calibrate=False):
    torch.set_num_threads(1)
    sites=coordinates()
    print(hashlib.sha256(data.read_bytes()).hexdigest())
    jobs0=list(jobs(sites,data))
    x,s=features([j[0] for j in jobs0])
    per=R*(s[:,6]*(1-s[:,2])-1)
    print(len(jobs0),per.min(),per.max())
    mask=(per>=155)&(per<300)
    if not mask.any():
        return
    group=[j for j,keep in zip(jobs0,mask) if keep]
    x,s=x[mask],s[mask]
    d=s.new_tensor([j[1] for j in group])
    u=controls(x[:,:27],json.loads((OLD/"combined.json").read_text()))
    p,_,ok=propagate(s,d,u)[1:]
    fit=json.loads((ROOT/"combined.json").read_text())
    _,pe,_,oke=predict(x,s,d,fit)
    def frame(pts,valid):
        xyz=transform([(tx+tof/2,*v,0,0,0,0) for (*_,tx,tof),v in zip(group,pts)])[:,1:4]/1000
        return [v if good else None for v,good in zip(xyz,valid)]
    sgp=[]
    for hist,horizon,*_ in group:
        sat=Satrec.twoline2rv(*hist[-1])
        err,r,_=sat.sgp4(sat.jdsatepoch,sat.jdsatepochF+horizon)
        sgp.append(None if err else r)
    estimates=dict(sgp4=frame([v or (1,1,1) for v in sgp],[v is not None for v in sgp]),
                   neural=frame(p.tolist(),ok),transfer=frame(pe.tolist(),oke))
    output=ROOT/"laser.csv"
    if calibrate:
        from research.native_msis import solve,controls as extract,scale_height,ROOT as dest
        X,U=extract(x,fit)
        H=scale_height([j[0][-1] for j in group],s)
        params=json.loads((dest/"settings.json").read_text())["combined"]
        _,pm,_,valid=solve(s,d,X,U,fit["mode"],H,params)
        estimates["msis"]=frame(pm.tolist(),valid)
        output=dest/(data.name+".csv")
    scores=[]
    for i,(_,_,h,k,day,station,tx,tof) in enumerate(group):
        a,b=site(sites[station],tx),site(sites[station],tx+tof)
        scores.append(dict(id=k,h=h,day=day,**{m:range_error(v[i],a,b,tof) for m,v in estimates.items()}))
    with output.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=scores[0])
        writer.writeheader()
        writer.writerows(scores)
    for k in ("26405",):
        for h in (1,3,7):
            a=np.array([[r[m] for m in estimates] for r in scores if r["id"]==k and r["h"]==h])
            if len(a):
                print(k,h,len(a),np.median(a,0).round(3),a.mean(0).round(3),sum(a[:,-1]<a[:,0]))


if __name__=="__main__":
    main()
