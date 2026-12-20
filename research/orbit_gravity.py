"""Development-only J3/J4 sensitivity at fixed original J2 fitted states."""
import numpy as np
import torch
from numba import njit
from research.compiled_orbit import rate, MU, R
from research.free_orbit import OUT, ROOT, read, DAY, elements
from research.s19_replay import FIXED,state
from research.full_train import FAIL,save_csv


@njit(cache=True)
def extended(t,y,area,env,feat):
    dy = rate(t,y,area,0.,env,FIXED,feat)
    p,f,g,h,k,L = y
    s,c = np.sin(L),np.cos(L)
    w,q = 1+f*c+g*s,1+h*h+k*k
    r = p/w
    z = 2*(h*s-k*c)/q
    # Unnormalized zonals, using the same inertial pole as the archived J2.
    a3 = -2.53215306e-6*MU/r**2*(R/r)**3
    a4 = -1.61098761e-6*MU/r**2*(R/r)**4
    A = 2*a3*z*(5*z*z-3)+5*a4*(35*z**4-30*z*z+3)/8
    lat = -a3*(15*z*z-3)/2-a4*(35*z**3-15*z)/2
    B,C = lat*2*(h*c+k*s)/q,lat*(2-q)/q
    drift = (h*s-k*c)*C/w
    tilt = q*C/(2*w)
    return dy+np.sqrt(p/MU)*np.array((2*p*B/w,A*s+((w+1)*c+f)*B/w-g*drift,
        -A*c+((w+1)*s+g)*B/w+f*drift,tilt*c,tilt*s,drift))


@njit(cache=True)
def propagate(y,end,area,env):
    feat = np.zeros(4)
    for i in range(int(np.ceil(end/60))):
        t = i*60.
        dt = min(60.,end-t)
        a = extended(t,y,area,env,feat)
        b = extended(t+dt/2,y+dt*a/2,area,env,feat)
        c = extended(t+dt/2,y+dt*b/2,area,env,feat)
        d = extended(t+dt,y+dt*c,area,env,feat)
        y = y+dt/6*(a+2*b+2*c+d)
        if not R+120000<y[0]/(1+y[1]*np.cos(y[5])+y[2]*np.sin(y[5]))<=R+2100000:
            raise ArithmeticError
    return y


if __name__=="__main__":
    rows = []
    for r in read(OUT/"numerical.json"):
        if r["split"]!="validation":
            continue
        path = ROOT/"prepared"/(r["id"]+".json")
        rec = read(path)
        with np.load(path.with_suffix(".npz")) as a:
            env = (*[a[f"arr_{j}"] for j in range(4)],a["arr_4"].item())
        y = elements(torch.tensor(rec["start"],dtype=torch.double)).numpy()
        shift,dp,area = rec["base"]
        y[0] += dp
        y[5] += shift/np.linalg.norm(rec["start"][:3])
        truth = np.asarray(r["truth"])
        try:
            new = np.linalg.norm(state(propagate(y,r["days"]*DAY,area,env))[:3]/1000-truth)
        except ArithmeticError:
            new = FAIL
        old = FAIL if r["p"] is None else np.linalg.norm(r["p"]-truth)
        rows.append(dict(id=r["id"],h=r["h"],j2=old,j234=new))
    save_csv(OUT/"gravity.csv",rows)
    for h in (7,30):
        for k in ("j2","j234"):
            a = np.array([r[k] for r in rows if r["h"]==h])
            print(h,k,len(a),np.median(a),a.mean(),np.quantile(a,.9),sum(a==FAIL))
