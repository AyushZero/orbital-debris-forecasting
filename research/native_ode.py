"""Continuous TLE mean-element dynamics with learned effective drag response.
The network controls rates before periodic reconstruction. No external propagator.
"""
from research.native_history import ROOT,build,np,torch,json,Path
from research.native_elements import mean,coefficients,decode,R
from torch import nn


def network():
    net=nn.Sequential(nn.Linear(27,24),nn.Tanh(),nn.Linear(24,8)).double()
    nn.init.zeros_(net[-1].weight)
    nn.init.zeros_(net[-1].bias)
    return net


def flow(s,d,rates,u,steps=8):
    i,O,e,w,M,n,a,b=s.T
    speed,drag,fast,slow,inc,node,ecc,feedback=u.tanh().T
    C=rates[7]
    # Day-based integration. Perturbation in recovered mean motion is in rad/min.
    acc=3*n*C*1440
    amp=acc.abs()*a*R*1440
    dn=speed*(.4+.015*amp.clamp(max=1000))/(a*R*1440)
    phase=0*n
    def rhs(t,y):
        # The current mean-motion perturbation alters height and hence density.
        drop=(2*a*R*y/(3*n)).clamp(-80,80)
        logdrag=.15*drag-.28*fast*torch.expm1(-t/1.5)-.4*slow*torch.expm1(-t/6)
        logdrag=logdrag+feedback*drop/180
        return acc*torch.expm1(logdrag)
    dt=d/steps
    for j in range(steps):
        half=dn+.5*dt*rhs(j*dt,dn)
        phase=phase+1440*dt*half
        dn=dn+dt*rhs((j+.5)*dt,half)
    # Additional mean plane and eccentricity rates, with nodal longitude compensation.
    dO=node*d*2e-5
    return dn,phase,inc*d*2e-5,dO,-i.cos()*dO,ecc*d*5e-5


def propagate(s,d,u=None,rates=None):
    rates=coefficients(s) if rates is None else rates
    z=mean(s,d,rates,None if u is None else flow(s,d,rates,u))
    return z,*decode(z)


@torch.no_grad()
def controls(x,weights):
    x=((x-x.new_tensor(weights["mu"]))/x.new_tensor(weights["sd"])).clamp(-4,4)
    net=network()
    out=[]
    for state in weights["nets"]:
        net.load_state_dict({k:x.new_tensor(v) for k,v in state.items()})
        out.append(net(x))
    return torch.stack(out).median(0).values


def forecast(pairs,days,weights=ROOT/"combined.json"):
    if not days or any(not .5<=d<=7.5 for d in days):
        raise ValueError("Forecasts support 0.5 to 7.5 days")
    x,s=build([pairs])
    per=R*(s[0,6]*(1-s[0,2])-1)
    if not 155<=per<300:
        raise ValueError("Study covers initial perigees of 155 to below 300 km")
    u=controls(x,json.loads(Path(weights).read_text()))
    z,p,v,ok=propagate(s.expand(len(days),-1),s.new_tensor(days),u.expand(len(days),-1))
    return [dict(days=d,position_km=r if good else None,velocity_km_s=w if good else None,valid=good)
            for d,r,w,good in zip(days,p.tolist(),v.tolist(),ok.tolist())]


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("--days",nargs="+",type=float,default=[1,3,7])
    args=parser.parse_args()
    print(json.dumps(dict(frame="TEME",forecasts=forecast(json.loads(args.history.read_text()),args.days)),allow_nan=False))
