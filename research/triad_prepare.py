"""Causal orbit reconstruction with a mean-element, numerical and SGP4 reference."""
import math
import numpy as np
from research.triad_arcs import ROOT,YEARS,read,lock,Path,Satrec,ProcessPoolExecutor
from research.energy_prepare import features as geometry,observed,transform,DAY,torch,digest,profile
from research.phase_windows import tangent,propagate,angle
from research.sgp4_states import clone

def secular(s,d):
    # First-order averaged J2 model. Mean motion in radians per minute.
    a=s.a*s.radiusearthkm
    e,i=s.ecco,s.inclo
    c=np.cos(i)
    n=np.sqrt(s.mu/a**3)
    j=1.5*s.j2*(s.radiusearthkm/(a*(1-e*e)))**2
    node=s.nodeo-n*d*DAY*j*c
    arg=s.argpo+n*d*DAY*j*(5*c*c-1)/2
    M=s.mo+n*d*DAY*(1+j*np.sqrt(1-e*e)*(3*c*c-1)/2)
    E=M
    for _ in range(7):
        E-=(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    alpha,beta=np.cos(node),np.sin(node)
    ex=np.array([alpha,beta,0.])
    ey=np.array([-beta*c,alpha*c,np.sin(i)])
    X=ex*np.cos(arg)+ey*np.sin(arg)
    Y=ey*np.cos(arg)-ex*np.sin(arg)
    return a*((np.cos(E)-e)*X+np.sqrt(1-e*e)*np.sin(E)*Y),a*n*(-np.sin(E)*X+np.sqrt(1-e*e)*np.cos(E)*Y)/(1-e*np.cos(E))


def context(sats,epochs):
    s=sats[-1]
    t=(epochs-epochs[-1])/DAY
    a=np.array([z.a*z.radiusearthkm for z in sats])
    b=np.array([z.bstar for z in sats])
    rate=np.array([z.ndot for z in sats])*1440**2*a
    n=s.no_kozai*1440
    estimates=[]
    for tau in (2.,7.,20.):
        w=np.exp(t/tau)
        slope=np.sum(t*w*(a-a[-1]))/np.sum(t*t*w)
        estimates.extend([-.75*n*slope,np.sqrt(np.average((a-a[-1]-slope*t)**2,weights=w))])
    mad=np.median(abs(b-np.median(b)))+1.e-6
    p,v=secular(s,0.)
    u=tangent(p,v)
    residual=[]
    for z,dt in zip(sats,t):
        y,_=secular(z,-dt)
        residual.append(angle(p,u,y)*np.linalg.norm(p))
    residual=np.asarray(residual)
    A=np.column_stack((t,t*t))
    drift,curv=np.linalg.lstsq(A*np.exp(t[:,None]/6),-residual*np.exp(t/6),rcond=None)[0]
    fields=np.arcsinh([b[-1]*1e4,np.median(b)*1e4,mad*1e4,(b[-1]-np.median(b))/mad,
                       rate[-1],np.median(rate),np.median(rate[-3:]),*estimates,drift,curv,
                       np.std(residual),np.sin(s.argpo),np.cos(s.argpo)])
    return fields.clip(-8,8).tolist(),float(rate[-1]),float(estimates[2])


def build(rec):
    sats=[Satrec.twoline2rv(*p) for p in rec["tle"]]
    x=transform([observed(s) for s in sats])[:,:7]
    extra,ndot,energy=context(sats,x[:,0])
    hs=sorted(rec["targets"],key=int)
    days=[rec["targets"][h]-rec["day"] for h in hs]
    s=sats[-1]
    smooth=clone(s,float(np.median([z.bstar for z in sats])))
    points=[]
    failed=[]
    for d in days:
        for pv in (secular(s,d),propagate(s,d),propagate(smooth,d)):
            failed.append(pv is None)
            p,v=pv if pv is not None else secular(s,d)
            points.append((x[-1,0]+d*DAY,*p,*v,0.))
    states=transform(points)[:,1:7]/1000
    physical=geometry(x,days)
    rows=[]
    for i,(h,d,r) in enumerate(zip(hs,days,physical)):
        row=dict(uid=rec["uid"],id=rec["id"],event=rec["event"],split=rec["split"],year=rec["year"],
                 h=int(h),days=d,epoch=x[-1,0]+d*DAY,per=rec["per"],n=s.no_kozai,axis=s.a*s.radiusearthkm,
                 ndot=ndot,energy=energy,x=r["x"]+extra,base=r["base"],numerical=r["p"],nu=r["u"])
        for j,m in enumerate(("independent","sgp4","median")):
            p,v=states[3*i+j,:3],states[3*i+j,3:]
            row[m]=None if failed[3*i+j] else p.tolist()
            row[m+"u"]=tangent(p,v).tolist()
        rows.append(row)
    return rows


def label(rows):
    files={y:read(ROOT/f"labels-{y}.json") for y in set(r["year"] for r in rows)}
    sats=[Satrec.twoline2rv(*files[r["year"]][r["uid"]][str(r["h"])]) for r in rows]
    targets=transform([observed(s) for s in sats])
    for r,s,t in zip(rows,sats,targets):
        assert abs(t[0]-r["epoch"])<.0001 and str(s.satnum)==r["id"]
        r.update(truth=(t[1:4]/1000).tolist(),rate=(s.no_kozai-r["n"])*1440*r["axis"],
                 accel=s.ndot*1440**2*r["axis"]*2)
    return rows


if __name__=="__main__":
    torch.set_num_threads(1)
    lock(ROOT/"inputs.json",{str(p):digest(p) for p in (Path(__file__),Path("research/triad_arcs.py"))})
    with ProcessPoolExecutor(4) as pool:
        for y in YEARS:
            path=ROOT/f"geometry-{y}.json"
            if path.exists():
                continue
            data=[r for r in read(ROOT/f"arcs-{y}.json") if r["targets"]]
            data.sort(key=lambda r:r["day"])
            for block in sorted({(int(observed(Satrec.twoline2rv(*r["tle"][-1]))[0]//DAY)-i)//15 for r in data for i in range(1,16)}):
                profile(block*15)
            print(y,len(data),flush=True)
            rows=[r for batch in pool.map(build,data,chunksize=4) for r in batch]
            lock(path,rows)
            print(len(rows),flush=True)
