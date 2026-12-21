"""Causal density, semi-major axis and multi-epoch state estimation."""
import numpy as np
from functools import lru_cache
from research.dynamic_data import ROOT,DAY,read,lock
from research.transfer_fit import weather,DEST,OUT,features,R,MU
from research.arc_robust import screen
from research.solar_features import daily

@lru_cache(1024)
def profile(day):
    path=ROOT/"profiles"/f"{day//15}.npy"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        a=daily(day//15)[1]
        np.save(path,a)
    return np.load(path)[day%15]


def forcing(r,density=profile):
    y=r["y"]
    e=np.hypot(y[1],y[2])
    axis=y[0]/(1-e**2)
    w=1-e*np.cos(2*np.pi*np.arange(32)/32)
    heights=(axis*w-R)/1000
    day=int(r["origin"]//DAY)
    grid=np.arange(150,2151,50)
    logdens=np.array([density(i) for i in range(day-15,day)])
    rho=np.exp([np.interp(heights,grid,z) for z in logdens])
    # Orbit-averaged power lost to drag, normalized to circular speed.
    rv=(rho*MU/axis*(2-w)**1.5/w**.5).mean(1)
    return .75*DAY**2*rv/1000,axis/1000


def kernel(t,frac,k):
    # Backwards integral of twice the density-weighted phase acceleration.
    edges=np.r_[np.arange(-15,1)-frac,0.]
    a=np.maximum(t[:,None],edges[:-1])
    b=np.maximum(t[:,None],edges[1:])
    return ((b-t[:,None])**2-(a-t[:,None])**2)@np.r_[k,k[-1]]


def encode(raw,density=profile):
    r=screen(raw)
    h=features(raw,weather())
    t=np.array(r["t"])
    s=np.array(r["res"])
    k,axis=forcing(r,density)
    g=kernel(t,r["origin"]%DAY/DAY,k/k.mean())
    A=np.column_stack([np.ones(len(t)),t,g])
    reg=np.diag([2.,.01,.01])
    def solve(weights):
        x=A*weights[:,None]
        return np.linalg.solve(x.T@x+reg,x.T@(s*weights))
    weights=np.ones(len(t))
    init=solve(weights)
    b=init
    for _ in range(3):
        delta=s-A@b
        scale=.25+1.4826*np.median(abs(delta))
        weights=np.exp(t/20)/np.hypot(1.,delta/(3*scale))
        b=solve(weights)
    recent=solve(weights*np.exp(t/6))
    # Nonnegative effective Cd*A/m inferred from several days, no catalogue B*.
    c=max(.00001,b[2])
    inv=c/k.mean()
    rate=k[-1]/k.mean()
    trend=k[-3:].mean()/k.mean()
    x=np.r_[h["x"][:18],np.arcsinh([b[0],b[1]-h["v"],(c-h["a"])*10,
                (recent[2]-c)/(c+.02),recent[1]-b[1],scale,np.std(k)/k.mean()]),
                np.log([rate,trend,k.mean()/10,inv/.02])]
    # Causal weather persistence relaxes toward the previous two weeks.
    base=[b[0],b[1],c,rate,axis,np.sqrt(MU/(axis*1000))/1000*DAY]
    return dict(raw,x=np.clip(x,-6,6).tolist(),base=base,inv=inv)


def prepare(name,rows):
    path=ROOT/(name+".json")
    if not path.exists():
        lock(path,[encode(r) for r in rows if r["p"] is not None and r["status"]=="ok"])
    print(name,len(read(path)),flush=True)


if __name__=="__main__":
    prepare("original",read(DEST/"train.json"))
    prepare("val",read(OUT/"aligned.json"))
    prepare("later",read(DEST.parent/"transfer-v3/solar.json"))
    prepare("external",read(ROOT/"states-2025.json"))
