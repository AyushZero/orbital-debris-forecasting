"""Independent TLE mean-element predictor. Days, km, radians. No SGP4 state conversion."""
import math
import numpy as np
import torch
from torch import nn

MU,R,J2=398600.8,6378.135,.001082616
TAU=2*math.pi


def elements(pair):
    l,b=pair
    if l[2:7]!=b[2:7]:
        raise ValueError("Object mismatch")
    i,node,arg,M=np.deg2rad([float(b[a:a+8]) for a in (8,17,34,43)])
    e=float("0."+b[26:33])
    n=float(b[52:63])*TAU
    drag=float(l[33:43])*TAU
    star=float(l[53:59])*10**(int(l[59:61])-5)
    return [float(l[20:32]),i,node,e,arg,M,n,drag,star]


def encode(pairs,d):
    if len(pairs)<3 or len({p[0][2:7]+p[0][18:20] for p in pairs})!=1 or not .5<=d<=8:
        raise ValueError("Need a single object and year, and a short forecast")
    z=np.array([elements(p) for p in pairs])
    t,i,node,e,arg,M,n,c,b=z[-1]
    age=t-z[:,0]
    if np.any(np.diff(age)>=0) or age[0]<7 or age[0]>14.001:
        raise ValueError("Need 7-14 days of chronological history")
    # Mean motion includes the first-order J2 contribution to mean anomaly.
    a=(MU/(n/86400)**2)**(1/3)
    j=1.5*J2*(R/a)**2/(1-e*e)**2
    a*=1+j*(3*np.cos(i)**2-1)*np.sqrt(1-e*e)/3
    rate=(n-z[:-1,6])/(2*age[:-1])
    recent=np.average(rate,weights=np.exp(-age[:-1]/2))
    norm=.0001+abs(c)
    x=[(a*(1-e)-R-250)/50,e*20,np.cos(i),np.log(d),
       *np.arcsinh([c*a,recent*a,(recent-c)/norm,(np.median(rate)-c)/norm,
                    (np.median(z[-4:,7])-c)/norm,np.std(rate)/norm,b*1e4,
                    np.median(z[:,8])*1e4,age[-2]])]
    return x,[i,node,e,arg,M,n,c,a,d]


def model():
    net=nn.Sequential(nn.Linear(13,20),nn.Tanh(),nn.Linear(20,3)).double()
    nn.init.zeros_(net[-1].weight)
    nn.init.zeros_(net[-1].bias)
    return net


def position(state,control,shape=True):
    """Integrate a bounded acceleration profile with 8 midpoint samples."""
    i,node,e,arg,M,n,c,a,d=state.T
    v,beta,slow=control.tanh().T
    t=d[:,None]*(torch.arange(8,dtype=d.dtype,device=d.device)+.5)/8
    # da/dt from Kepler's law. Concentration of drag near perigee
    # weakens density feedback as the apogee shrinks on eccentric orbits.
    drop=4*a*c.clamp(min=0)/(3*n)
    fraction=1/(1+a*e/50) if shape else torch.ones_like(a)
    feedback=(drop*fraction/55)[:,None]*t
    logscale=.4*beta[:,None]+.6*slow[:,None]*(-torch.expm1(-t/2))+feedback.clamp(max=1.2)
    acc=2*c[:,None]*logscale.exp()
    phase=((d[:,None]-t)*acc).mean(1)*d+v*(1/a+.03*c.abs())*d
    j=1.5*J2*(R/a)**2/(1-e*e)**2
    node=node-n*d*j*i.cos()
    arg=arg+n*d*j*(5*i.cos()**2-1)/2
    M=M+n*d+phase
    # Mean motion and eccentricity changes, first-order perigee retention.
    loss=(2*a*d*acc.mean(1)/(3*n)).clamp(0,200)
    if shape:
        e=(e-loss*(1-fraction)/a).clamp(min=0)
    a=a-loss
    E=M
    for _ in range(5):
        E=E-(E-e*E.sin()-M)/(1-e*E.cos())
    X,Y=a*(E.cos()-e),a*(1-e*e).sqrt()*E.sin()
    x,y=X*arg.cos()-Y*arg.sin(),X*arg.sin()+Y*arg.cos()
    return torch.stack([x*node.cos()-y*i.cos()*node.sin(),x*node.sin()+y*i.cos()*node.cos(),y*i.sin()],1)


def forecast(pairs,days,weights,periodic=False):
    import json
    with open(weights) as f:
        data=json.load(f)
    features,states=zip(*(encode(pairs,d) for d in days))
    x=torch.tensor(features,dtype=torch.double)
    X=((x-x.new_tensor(data["mu"]))/x.new_tensor(data["sd"])).clamp(-4,4)
    controls=[]
    with torch.no_grad():
        for state in data["nets"]:
            net=model()
            net.load_state_dict({k:x.new_tensor(v) for k,v in state.items()})
            controls.append(net(X))
        state=x.new_tensor(states)
        points=position(state,torch.stack(controls).median(0).values)
        if periodic:
            from research.raw_periodic import instantaneous
            points=instantaneous(points,state)
        return points.tolist()


if __name__=="__main__":
    import argparse,json
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("weights",type=Path)
    parser.add_argument("--days",type=float,nargs="+",default=[1,3,7])
    parser.add_argument("--periodic",action="store_true")
    args=parser.parse_args()
    points=forecast(json.loads(args.history.read_text()),args.days,args.weights,args.periodic)
    print(json.dumps(dict(days=args.days,teme_approx_km=points),allow_nan=False))
