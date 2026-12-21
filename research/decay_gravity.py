"""J16 sensitivity using the same history and forecast integrator as dynamic_gravity."""
from pathlib import Path
from numba import njit
from research.orbit_gravity import MU,R,extended
from research.arc_axis import erfa,Time,env,elements,state,phase,DAY,torch,np
from research.dynamic_history import ROOT,read,lock,encode
from research.orbit_transfer import transform,observed,Satrec
from concurrent.futures import ProcessPoolExecutor


def zonals(degree=16):
    coeff=np.zeros(degree+1)
    with Path("data/raw/EGM96.gfc").open() as f:
        for line in f:
            a=line.split()
            if not a or a[0]!="gfc":
                continue
            l,m=map(int,a[1:3])
            if l>degree:
                break
            if not m and l>4:
                coeff[l]=-np.sqrt(2*l+1)*float(a[3])
    assert np.count_nonzero(coeff)==degree-4
    return coeff


@njit(cache=True)
def field(t,y,coeff,env,feat):
    dy=extended(t,y,0.,env,feat)
    p,f,g,h,k,L=y
    s,c=np.sin(L),np.cos(L)
    w,q=1+f*c+g*s,1+h*h+k*k
    r=p/w
    z=2*(h*s-k*c)/q
    prev,cur=1.,z
    dp,dc=0.,1.
    A,lat=0.,0.
    for n in range(2,len(coeff)):
        prev,cur=cur,((2*n-1)*z*cur-(n-1)*prev)/n
        dp,dc=dc,((2*n-1)*(prev+z*dc)-(n-1)*dp)/n
        strength=coeff[n]*MU/r**2*(R/r)**n
        A+=strength*(n+1)*cur
        lat-=strength*dc
    B,C=lat*2*(h*c+k*s)/q,lat*(2-q)/q
    drift=(h*s-k*c)*C/w
    tilt=q*C/(2*w)
    return dy+np.sqrt(p/MU)*np.array((2*p*B/w,A*s+((w+1)*c+f)*B/w-g*drift,
        -A*c+((w+1)*s+g)*B/w+f*drift,tilt*c,tilt*s,drift))

@njit(cache=True)
def back(y,times,env,coeff,upper=2100000.):
    feat = np.zeros(4)
    out = np.empty((len(times),6))
    out[-1] = y
    t = times[-1]
    for i in range(len(times)-2,-1,-1):
        direction = 1. if times[i]>t else -1.
        while direction*(times[i]-t)>0:
            end = min(times[i],t+60.) if direction>0 else max(times[i],t-60.)
            dt = end-t
            a = field(t,y,coeff,env,feat)
            b = field(t+dt/2,y+dt*a/2,coeff,env,feat)
            c = field(t+dt/2,y+dt*b/2,coeff,env,feat)
            d = field(end,y+dt*c,coeff,env,feat)
            y = y+dt/6*(a+2*b+2*c+d)
            t = end
            if not R+120000<y[0]/(1+y[1]*np.cos(y[5])+y[2]*np.sin(y[5]))<=R+upper:
                raise ArithmeticError
        out[i] = y
    return out


def aligned(x,days):
    coeff=zonals()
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
        z = back(y,t,local(x[0,0]),coeff,4000000.)
        pos = np.stack([state(s)[:3] for s in z])
        residual = -phase(pos,x,True)[0]/1000
    except ArithmeticError:
        raise
    hist = dict(t=((t-t[-1])/DAY).tolist(),res=residual.tolist(),status="ok",
                origin=x[-1,0],y=y.tolist())
    orbit = local(x[-1,0])
    states = []
    for d in days:
        try:
            z = state(back(y,np.array([d*DAY,0.]),orbit,coeff,4000000.)[0])/1000
            p = z[:3]@rot
            axis = np.cross(p,z[3:]@rot)
            states.append((p.tolist(),np.cross(axis/np.linalg.norm(axis),p).tolist()))
        except ArithmeticError:
            states.append((None,None))
    return hist,states


from research.energy_prepare import history,attach,drivers
from research.decay_inventory import ROOT as DEST


def one(rec):
    x=history(rec)
    hs=sorted(rec["epochs"],key=int)
    days=[(rec["epochs"][h]-rec["origin"])/DAY for h in hs]
    hist,states=aligned(x,days)
    first=states[0]
    z=attach(encode(dict(**hist,days=days[0],p=first[0],u=first[1])),x)
    return [dict(id=rec["id"],origin=rec["origin"],h=int(h),p=p,u=u,days=d,
                 base=z["base"],x=z["x"]+drivers(int(rec["origin"]//DAY)))
            for h,d,(p,u) in zip(hs,days,states)]


if __name__=="__main__":
    torch.set_num_threads(1)
    val=[r for name in ("later","modern") for r in read(DEST.parent/"energy-v2"/(name+".json"))
         if r["split"]=="validation" and r["cloud"]=="fengyun" and r["x"][0]>=.4]
    keys={(r["id"],r["origin"]) for r in val}
    tasks=[r for path in (ROOT/"inputs-2024.json",ROOT.parent/"transfer-v3/solar-inputs.json")
           for r in read(path) if (r["id"],r["origin"]) in keys]
    with ProcessPoolExecutor(4) as pool:
        rows=[z for g in pool.map(one,tasks,chunksize=4) for z in g]
    lock(DEST/"j16.json",rows)
    print(len(val),len(rows))
