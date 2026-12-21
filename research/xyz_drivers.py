"""Direct 32-day solar and geomagnetic driver forecasts fitted before 2006."""
from functools import lru_cache
import pymsis
from research.transfer_fit import weather
from research.dynamic_history import forcing,R,MU
from research.xyz_predict import ROOT,OLD,torch,np,read,lock,nets,enrich
from research.dynamic_fit import pack,distance


def design(a):
    # Prior 54 days include two approximate solar rotations.
    z=a[-54:]
    return np.r_[1.,(z[:,0]-120)/60,np.log1p(z[:,1])/3,(a[:,0].mean()-120)/60]


@lru_cache(None)
def coefficients():
    w=weather()
    hist=np.array([w[str(i)][:2] for i in range(0,13149)])  # ends 2005-12-31
    features=np.stack([design(hist[i-81:i]) for i in range(81,len(hist)-31)])
    targets=np.stack([hist[i:i+32].reshape(-1) for i in range(81,len(hist)-31)])
    return np.linalg.solve(features.T@features+5*np.eye(features.shape[1]),features.T@targets)


@lru_cache(300)
def predict_density(day):
    if day<13149:
        raise ValueError("Driver experiment requires a post-2005 origin")
    w=weather()
    past=np.array([w[str(i)][:2] for i in range(day-81,day)])
    drivers=(design(past)@coefficients()).reshape(32,2).clip([60,1],[400,300])
    series=np.r_[past[:,0],drivers[:,0]]
    avg=np.array([series[i:i+81].mean() for i in range(32)])
    grid=np.arange(150,2151,50)
    i,j,k,l=np.indices((32,len(grid),3,4)).reshape(4,-1)
    rho=pymsis.calculate((day+i).astype("datetime64[D]").astype("datetime64[s]"),90.*l,60.*(k-1),grid[j],
          f107s=series[i+80],f107as=avg[i],aps=np.repeat(drivers[i,1,None],7,axis=1),version=2.0)[:,0]
    return np.log(rho.reshape(32,len(grid),12).astype(float).mean(-1))


def response(r):
    day=int(r["origin"]//86400)
    log=predict_density(day)
    past,_=forcing(r)
    y=r["y"]
    e=np.hypot(y[1],y[2])
    axis=y[0]/(1-e*e)
    w=1-e*np.cos(2*np.pi*np.arange(32)/32)
    heights=(axis*w-R)/1000
    rho=np.exp([np.interp(heights,np.arange(150,2151,50),z) for z in log])
    k=.75*86400**2/1000*(rho*MU/axis*(2-w)**1.5/w**.5).mean(1)
    idx=np.floor(r["origin"]%86400/86400+r["days"]*nets()[0].nodes.numpy()).astype(int)
    return k[idx]/past.mean()


@torch.no_grad()
def predicted(rows):
    x,d,b,p,u,q=pack(rows)
    ratios=torch.tensor(np.stack([response(r) for r in rows]))
    estimates=[]
    for net in nets():
        s,v,accel,_=net.dynamics(x,d,b)
        w=net.head(x).tanh()[:,4]
        density=1+(b[:,3:4]-1)*torch.exp(-d[:,None]*net.nodes/(3*w.exp()[:,None]))
        estimates.append(s+v*d+d.square()*(accel/density*ratios*(1-net.nodes)*net.weights).sum(1))
    return torch.stack(estimates).mean(0)


if __name__=="__main__":
    torch.set_num_threads(1)
    scores=[]
    for yr,f in ((2022,"later"),(2024,"modern")):
        rows=[enrich(r) for r in read(OLD/(f+".json")) if r["split"]=="validation"]
        x,d,b,p,u,q=pack(rows)
        e=distance(predicted(rows),p,u,q).numpy()
        for r,a in zip(rows,e):
            scores.append(dict(year=yr,h=r["h"],id=r["id"],error=float(a)))
        for h in (7,30):
            z=e[(d.numpy()>20)==(h==30)]
            print(yr,h,len(z),np.median(z),np.mean(z),flush=True)
    lock(ROOT/"weather-causal.json",scores)
