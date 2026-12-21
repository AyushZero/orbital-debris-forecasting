"""Single independent mean-element Neural ODE. Input TLEs, output approximate TEME km."""
import json
from pathlib import Path
from research.raw_orbit import encode,elements,torch,nn,np,R,J2,MU
from research.raw_periodic import instantaneous
from research.unified_env import moments,drivers

def inputs(rows):
    states=np.array([r["state"] for r in rows])
    epochs,w=zip(*(drivers(r["pair"]) for r in rows))
    rates=np.vstack([moments(states[j:j+256],epochs[j:j+256]) for j in range(0,len(rows),256)])
    x=np.array([r["x"][:3]+r["x"][4:] for r in rows])
    return np.column_stack((x,w)),np.column_stack((states,rates))


def network(width):
    model=nn.Sequential(nn.Linear(width,24),nn.Tanh(),nn.Linear(24,5)).double()
    nn.init.zeros_(model[-1].weight)
    nn.init.zeros_(model[-1].bias)
    return model


def integrate(s,controls,steps=8):
    """Explicit midpoint integration of motion and drag feedback, time in days."""
    i,O,e,w,M,n,c,a,d,di,dO,de,edw,retention=s.T
    bias,beta,transient,slow,height=controls.tanh().T
    dn=bias*(1/a+.03*c.abs())
    phase=n*0
    dt=d/steps
    def rhs(t,z):
        loss=2*a*z/(3*n)
        feedback=(loss*(1-retention)/(55+15*height)).clamp(-.4,1.2)
        drag=.35*beta-.4*transient*torch.expm1(-t/1.2)-.5*slow*torch.expm1(-t/6)
        return 2*c*(feedback+drag).exp()
    for k in range(steps):
        mid=dn+.5*dt*rhs(dt*k,dn)
        phase=phase+dt*mid
        dn=dn+dt*rhs(dt*(k+.5),mid)
    loss=(2*a*dn/(3*n)).clamp(-10,200)
    e1=(e-retention*loss/a+de*d).clamp(min=0)
    # Integrated J2 rates with leading J2 squared corrections, plus averaged zonals.
    ci=i.cos()
    j=1.5*J2*(R/(a*(1-e*e)))**2
    q=j*(n*d+7*phase/3)
    q2=j*j*n*d/3
    O=O-q*ci+.5*q2*(4-19*ci**2)*ci+dO*d
    w=w+q*(5*ci**2-1)/2+q2*(7-114*ci**2+395*ci**4)/16
    i=i+di*d
    longitude=M+n*d+phase+w
    dw=torch.atan2(edw*d,e1+1.e-12)
    w=w+dw
    e=torch.hypot(e1,edw*d)
    a=a-loss
    M=longitude-w
    E=M
    for _ in range(5):
        E=E-(E-e*E.sin()-M)/(1-e*E.cos())
    X,Y=a*(E.cos()-e),a*(1-e*e).sqrt()*E.sin()
    x,y=X*w.cos()-Y*w.sin(),X*w.sin()+Y*w.cos()
    p=torch.stack([x*O.cos()-y*i.cos()*O.sin(),x*O.sin()+y*i.cos()*O.cos(),y*i.sin()],1)
    current=torch.stack([i,O,e,w,M,n,c,a,0*d],1)
    return instantaneous(p,current)


def target(pair):
    _,i,O,e,w,M,n,c,_=elements(pair)
    a=(MU/(n/86400)**2)**(1/3)
    a*=1+.5*J2*(R/a)**2*(3*np.cos(i)**2-1)/(1-e**2)**1.5
    return [i,O,e,w,M,n,c,a,0,0,0,0,0,0]


def tensor(x):
    return torch.as_tensor(x,dtype=torch.double)


@torch.no_grad()
def predict(x,s,weights):
    X=((x-tensor(weights["mu"]))/tensor(weights["sd"])).clamp(-4,4)
    net=network(x.shape[1])
    out=[]
    for state in weights["nets"]:
        net.load_state_dict({k:tensor(v) for k,v in state.items()})
        out.append(net(X))
    return integrate(s,torch.stack(out).median(0).values)


def forecast(pairs,days,weights):
    rows=[]
    for d in days:
        x,s=encode(pairs,d)
        if not 155<=s[7]*(1-s[2])-R<300:
            raise ValueError("Model covers 155-300 km initial mean perigee")
        rows.append(dict(pair=pairs[-1],x=x,state=s))
    x,s=inputs(rows)
    return predict(tensor(x),tensor(s),json.loads(Path(weights).read_text())).tolist()


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path)
    parser.add_argument("weights",type=Path)
    parser.add_argument("--days",nargs="+",type=float,default=[1,3,7])
    args=parser.parse_args()
    print(json.dumps(dict(days=args.days,teme_km=forecast(json.loads(args.history.read_text()),args.days,args.weights)),allow_nan=False))
