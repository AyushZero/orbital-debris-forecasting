"""Time-dependent forcing and neural acceleration in a local orbital frame."""
import json
from pathlib import Path
import numpy as np
import torch
from torch import nn
from research.unified_ode import integrate,inputs,tensor,encode,elements,R,J2
from research.unified_env import drivers,moments,DAY

ROOT=Path("results/coupled-v1")


def history(pairs):
    z=np.array([elements(p) for p in pairs])
    age=z[-1,0]-z[:-1,0]
    n,c=z[-1,6:8]
    rate=(n-z[:-1,6])/(2*age)
    scale=max(abs(c),.0001)
    # Local mean-motion fit regularized to the latest mean-motion derivative.
    X=np.column_stack([np.ones(len(age)),-2*age])
    y=z[:-1,6]-n+2*age*c
    weights=np.exp(-age/1.5)
    for _ in range(3):
        beta=np.linalg.solve(X.T@(weights[:,None]*X)+np.diag([4.,2.]),X.T@(weights*y))
        res=y-X@beta
        weights=np.exp(-age/1.5)/np.hypot(1,res/(.0001+np.median(abs(res))))
    return np.arcsinh([beta[0]/scale,beta[1]/scale,(rate[-1]-c)/scale,
                      np.median(abs(rate-np.median(rate)))/scale,np.std(z[-4:,7])/scale,
                      np.median(abs(res))/scale])


def refresh(states,epochs,steps=4):
    # Predictor-corrector quadrature along a secular reference orbit, no target information.
    i,O,e,w,M,n,c,a,d=states[:,:9].T
    j=1.5*J2*(R/(a*(1-e*e)))**2
    rates=[]
    for k in range(steps):
        t=d*(k+.5)/steps
        drop=(4*a*c*t/(3*n)).clip(0,150)
        s=states[:,:9].copy()
        s[:,1]=O-j*n*t*np.cos(i)
        s[:,3]=w+j*n*t*(5*np.cos(i)**2-1)/2
        s[:,7]=a-drop
        s[:,2]=(e-states[:,13]*drop/a).clip(min=0)
        rates.append(moments(s,epochs+t*DAY))
    return np.mean(rates,0)


def prepare(rows,pairs):
    x,s=inputs(rows)
    epochs=np.array([drivers(r["pair"])[0] for r in rows])
    rates=np.vstack([refresh(s[i:i+256],epochs[i:i+256]) for i in range(0,len(s),256)])
    z=s.copy()
    z[:,9:]=rates
    # Mirror the density training basis without importing the scoring pipeline.
    f,ap,short,day,prev,peak,diff,trend=x[:,12:20].T
    features=np.column_stack([np.ones(len(x)),x[:,12:20],np.maximum(0,peak-3),np.maximum(0,ap-3),
                              np.maximum(0,day-prev),(day-prev)*f,(short-day)*day,day*day,
                              peak-day,abs(diff),peak*day])
    rho=features@np.array(json.loads((ROOT/"rho.json").read_text()))
    h=np.array([history(p) for p in pairs])
    return tensor(np.column_stack([x,rho.clip(-.7,.7),h])),tensor(s),tensor(z)


def network():
    net=nn.Sequential(nn.Linear(31,24),nn.Tanh(),nn.Linear(24,7)).double()
    nn.init.zeros_(net[-1].weight)
    nn.init.zeros_(net[-1].bias)
    return net


def dynamics(s,u):
    # First harmonics of radial and normal acceleration. Averaged Gauss rates
    # for near circular orbits, a_R = 2 v de/dt sin(f), a_N = 2 v di/dt cos(u).
    i,O,e,w,M,n,c,a,d,di,dO,de,edw,ret=s.T
    v,beta,fast,slow,height,radial,normal=u.T
    local=torch.stack([i,O,e,w,M,n,c,a,d,di+normal.tanh()*2e-5,dO,
                       de+radial.tanh()*8e-5,edw,ret],1)
    return integrate(local,torch.stack([v,beta,fast,slow,height],1))


@torch.no_grad()
def control(x,fit):
    X=((x-tensor(fit["mean"]))/tensor(fit["sd"])).clamp(-4,4)
    out=[]
    net=network()
    for weights in fit["nets"]:
        net.load_state_dict({k:tensor(v) for k,v in weights.items()})
        out.append(net(X))
    return torch.stack(out).median(0).values


def forecast(pairs,days,model=ROOT/"combined.json"):
    rows=[]
    for d in days:
        x,s=encode(pairs,d)
        if not 155<=s[7]*(1-s[2])-R<300:
            raise ValueError("Outside study perigee")
        rows.append(dict(x=x,state=s,pair=pairs[-1]))
    x,_,s=prepare(rows,[pairs]*len(rows))
    return dynamics(s,control(x,json.loads(Path(model).read_text()))).tolist()

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("--days",type=float,nargs="+",default=[1,3,7])
    args=parser.parse_args()
    print(json.dumps(dict(days=args.days,teme_km=forecast(json.loads(args.history.read_text()),args.days)),allow_nan=False))
