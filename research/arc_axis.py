"""Check alignment of the gravity axis with the celestial intermediate pole at origin."""
import erfa
import numpy as np
from astropy.time import Time
from research.arc_robust import (OUT,arc,read,DAY,CLEAN,screen,encode,load,shift,pack,
                                distance,torch,FAIL,atomic,save_csv)
from research.arc_motion import env,back,elements,state,phase
from concurrent.futures import ProcessPoolExecutor


def aligned(x,days):
    epoch = Time(x[-1,0],format="unix").tt
    rot = erfa.c2i06a(epoch.jd1,epoch.jd2)
    x = x.copy()
    x[:,1:4] = x[:,1:4]@rot.T
    x[:,4:7] = x[:,4:7]@rot.T
    def local(t):
        b,*args = env(t)
        return ((b.reshape(-1,3)@rot.T).reshape(-1,6),*args)
    y = elements(torch.tensor(x[-1,1:7])).numpy()
    t = x[:,0]-x[0,0]
    try:
        z = back(y,t,local(x[0,0]),4000000.)
        pos = np.stack([state(s)[:3] for s in z])
        residual = -phase(pos,x,True)[0]/1000
    except ArithmeticError:
        return arc(np.column_stack((x[:,0],x[:,1:4]@rot,x[:,4:7]@rot)),days,True)
    hist = dict(t=((t-t[-1])/DAY).tolist(),res=residual.tolist(),status="ok",
                origin=x[-1,0],y=y.tolist())
    orbit = local(x[-1,0])
    states = []
    for d in days:
        try:
            z = state(back(y,np.array([d*DAY,0.]),orbit,4000000.)[0])/1000
            p = z[:3]@rot
            axis = np.cross(p,z[3:]@rot)
            states.append((p.tolist(),np.cross(axis/np.linalg.norm(axis),p).tolist()))
        except ArithmeticError:
            states.append((None,None))
    return hist,states


def one(rows):
    r = rows[0]
    x = np.load(CLEAN/(r["id"]+".npy"))[:len(r["t"]),:7]
    assert x[-1,0]==r["origin"]
    hist,states = aligned(x,[s["days"] for s in rows])
    return [dict(s,**hist,p=p,u=u) for s,(p,u) in zip(rows,states)]


if __name__=="__main__":
    torch.set_num_threads(1)
    groups = {}
    for r in read(OUT/"val.json"):
        groups.setdefault(r["id"],[]).append(r)
    with ProcessPoolExecutor(4) as pool:
        rows = [r for batch in pool.map(one,groups.values()) for r in batch]
    atomic(OUT/"aligned.json",rows)
    weather = read(CLEAN/"weather.json")
    x,d,v,a,p,u,q = pack([encode(screen(r),weather) for r in rows if r["p"] is not None])
    it = iter(distance(shift(load("rolling"),x,d,v,a),p,u,q).tolist())
    scores = [dict(id=r["id"],h=r["h"],km=next(it) if r["p"] is not None else FAIL) for r in rows]
    save_csv(OUT/"aligned.csv",scores)
    for h in (7,30):
        e = np.array([r["km"] for r in scores if r["h"]==h])
        print(h,np.median(e),e.mean(),np.quantile(e,.9),sum(e==FAIL))
