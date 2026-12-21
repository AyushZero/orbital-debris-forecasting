"""Causal local rate, changing effective drag and storm relaxation inputs."""
from research.delft_fit import (np,torch,nn,Satrec,observed,setup,apply,ARMS,ROOT as DELFT,OLD,A,B,
                                read,lock,records,targets,SEEDS,error,FAIL)
from research.delft_density import weather
from research.storm_inventory import ROOT
from research.triad_prepare import tangent,secular,angle


def changes(rec):
    sats=[Satrec.twoline2rv(*p) for p in rec["tle"]]
    s=sats[-1]
    a=s.a*s.radiusearthkm
    t=np.array([(z.jdsatepoch-s.jdsatepoch)+(z.jdsatepochF-s.jdsatepochF) for z in sats])
    if np.any(np.diff(t)<=0):
        raise ValueError("History must have increasing epochs")
    b=np.array([z.bstar for z in sats])*1e4
    v=np.array([z.no_kozai-s.no_kozai for z in sats])*1440*a
    nd=s.ndot*1440**2*a
    # Historical phase and motion referenced to a locally accelerating orbit.
    dt=t[:-1]
    rate=[]
    for z,d in zip(sats[:-1],dt):
        p,u=secular(s,d)
        q,_=secular(z,0)
        phase=angle(p,tangent(p,u),q)*np.linalg.norm(p)
        rate.append((phase-nd*d*d)/d)
    w=np.exp((dt-dt[-1])/1.5)
    speed=np.average(np.clip(rate,-50,50),weights=w)
    slope=np.average(v[:-1]/(2*dt),weights=w)
    recent=np.average(b,weights=np.exp(t/2))
    hist=np.median(b)
    scale=1+abs(hist)
    j=int(observed(s)[0]//10800)
    data=weather()
    ap=np.log1p([data[k//8][1+k%8] for k in range(j-1,j-25,-1)])
    peak=np.argmax(ap)
    return [*np.arcsinh([speed,rate[-1],-dt[-1],(slope-nd)/(1+abs(nd)),
                         (recent-hist)/scale,(b[-1]-recent)/scale,np.median(abs(np.diff(b)))/scale]),
            ap[0],ap[:4].mean()-ap[4:12].mean(),ap.max(),peak/8,
            max(0,ap.max()-3)*np.exp(-peak/8),data[j//8-1][0]/100]


def prepare(rows,arcs):
    extra={r["uid"]:None for r in rows}
    for k in extra:
        extra[k]=changes(arcs[k])
    setup(rows,arcs)
    params=read(DELFT/"models.json")
    for r in rows:
        r["extra"]=extra[r["uid"]]
        for m,key,u in (("independent","independent","independentu"),("numerical","numerical","nu"),("hybrid","sgp4","sgp4u")):
            if r[key] is not None:
                n=np.cross(r[key],r[u])
                r["normal_"+m]=(n/np.linalg.norm(n)).tolist()
    for m in ARMS:
        apply(rows,m,params[m])
        for r in rows:
            r["delft_"+m]=r[m]


def development(split):
    path=ROOT/(split+"-input.json")
    if not path.exists():
        arcs={r["uid"]:r for folder in (A,B,OLD) for f in folder.glob("arcs-*.json")
              for r in read(f) if r["split"]==split}
        rows=[r for r in records(split) if r["per"]<(400 if split=="train" else 300)]
        prepare(rows,arcs)
        lock(path,rows)
    return targets(read(path))


if __name__=="__main__":
    torch.set_num_threads(1)
    for s in ("train","validation"):
        print(s,len(development(s)),flush=True)
