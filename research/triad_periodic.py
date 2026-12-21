"""Fit mean-to-instantaneous position corrections from training epochs only."""
from research.triad_fit import ROOT,YEARS,read,lock,np,torch,Satrec,secular,tangent,collect,predictions,save_csv,Path,digest
from research.phase_windows import propagate
from functools import lru_cache


def basis(s,d):
    p,v=secular(s,d)
    R=p/np.linalg.norm(p)
    W=np.cross(R,v)
    W/=np.linalg.norm(W)
    T=np.cross(W,R)
    u=np.arctan2(R[2],T[2])
    harmonics=[1.,*[z for k in (1,2,3) for z in (np.cos(u*k),np.sin(u*k))]]
    c=np.cos(s.inclo)
    orbit=[1.,c,c*c,c**3,np.sin(s.inclo),s.ecco*np.sin(s.argpo),
           s.ecco*np.cos(s.argpo),1/s.a-1]
    return np.outer(orbit,harmonics).ravel(),np.array((R,T,W))


def fit():
    X,Y=[],[]
    seen=set()
    for y in YEARS:
        for r in read(ROOT/f"arcs-{y}.json"):
            if r["split"]!="train":
                continue
            for pair in r["tle"]:
                if pair[0] in seen:
                    continue
                seen.add(pair[0])
                s=Satrec.twoline2rv(*pair)
                state=propagate(s,0.)
                if state is None:
                    continue
                f,axes=basis(s,0.)
                X.append(f)
                Y.append(axes@(state[0]-secular(s,0.)[0]))
    A=np.asarray(X)
    w=np.linalg.solve(A.T@A+.03*np.eye(A.shape[1]),A.T@Y)
    lock(ROOT/"periodic.json",dict(n=len(X),coef=w.tolist()))


@lru_cache(None)
def coeff():
    return np.asarray(read(ROOT/"periodic.json")["coef"])


def correct(r,p,s):
    if p is None:
        return None
    radius=np.linalg.norm(p)
    ref=np.array(r["independent"])
    tan=np.array(r["independentu"])
    phase=np.arctan2(tan@p,ref@p)
    f,_=basis(s,r["days"]+phase/(1440*s.no_kozai))
    w=np.cross(ref,tan)
    w/=np.linalg.norm(w)
    unit=np.asarray(p)/radius
    return (p+(f@coeff())@np.array([unit,np.cross(w,unit),w])).tolist()


def candidates(rows,records):
    out=predictions(rows)
    for row,r in zip(out,rows):
        sat=Satrec.twoline2rv(*records[r["uid"]]["tle"][-1])
        row["periodic"]=correct(r,row["independent"],sat)
        # Experimental hybrid: robust angular median, avoiding position averaging across wraps.
        a=row["hybrid"]
        if a is None:
            row["blend"]=row["numerical"]
            continue
        a=np.asarray(a)
        v=np.cross(row["sgp4"],r["sgp4u"])
        v/=np.linalg.norm(v)
        t=np.cross(v,a)
        angles=[np.arctan2(t@row[m],np.asarray(a)@row[m]) for m in ("periodic","numerical") if row[m] is not None]
        delta=np.median([0.,*angles])
        row["blend"]=(a*np.cos(delta)+t*np.sin(delta)).tolist()
    return out


if __name__=="__main__":
    torch.set_num_threads(1)
    fit()
    records={r["uid"]:r for y in YEARS for r in read(ROOT/f"arcs-{y}.json") if r["split"]=="validation"}
    data=collect("validation")
    from research.triad_fit import label
    from research.energy_fit import error
    pred=candidates(data,records)
    label(data)
    scores=read(ROOT/"validation.json")
    for e,r,t in zip(scores,pred,data):
        assert e["uid"]==r["uid"]==t["uid"] and e["h"]==r["h"]==t["h"]
        for m in ("periodic","blend"):
            e[m]=error(r[m],t["truth"])
    lock(ROOT/"validation-all.json",scores)
    for lo in (True,False):
        for h in (1,3,7,30):
            g=[r for r in scores if r["h"]==h and (r["per"]<445)==lo]
            print(lo,h,np.round([np.median([r[m] for r in g]) for m in ("sgp4","periodic","numerical","hybrid","blend")],3))

