"""Integrated mean-motion drag with history-conditioned initial state. Days, km."""
from research.native_history import build, time, ROOT as OLD, json, np, torch, Path
from research.native_elements import R, initial, coefficients, mean, decode
from torch import nn

ROOT=OLD.parent/"native-transfer-v1"


def features(tracks):
    x,s=build(tracks)
    extra=[]
    for arc,state in zip(tracks,s.tolist()):
        t=time(arc[-1])
        age=np.array([(t-time(p)).total_seconds()/86400 for p in arc[:-1]])
        valid=age>=.06
        age=age[valid]
        if not len(age):
            raise ValueError("No separated observations")
        n=np.array([float(b[52:63]) for _,b in arc])
        a=state[6]*R
        c=float(arc[-1][0][33:43])*2*np.pi*a
        est=np.pi*a*(n[-1]-n[:-1][valid])/age
        scale=1+abs(c)
        # Shorten memory when recent drag departs from the historical rate.
        med=np.median(est)
        spread=np.median(abs(est-med))
        tau=.5+5/(1+abs(np.median(est[-3:])-med)/(.05*scale+spread))
        w=np.exp(-age/tau)
        rate=np.average(est.clip(med-3*(spread+.1*scale),med+3*(spread+.1*scale)),weights=w)
        # Fit an epoch mean-motion offset after removing reported quadratic drift.
        bias=np.average(2*(c-est)*age,weights=w/(age+.15)**2)
        extra.append([c,rate,tau,med,spread,bias])
    c,rate,tau,med,spread,bias=s.new_tensor(extra).T
    scale=1+c.abs()
    nominal=x[:,4].sinh()
    f=torch.stack((c,(c-nominal)/scale,(rate-c)/scale,tau,(med-c)/scale,
                   spread/scale,bias/scale),1).asinh()
    return torch.cat((x,f),1),s


def network():
    net=nn.Sequential(nn.Linear(34,24),nn.Tanh(),nn.Linear(24,8)).double()
    nn.init.zeros_(net[-1].weight)
    nn.init.zeros_(net[-1].bias)
    return net


def propagate(s,d,x,u,mode="full",rates=None,*,atmosphere=None,blend=0.,velocity=1.,
              log_density=None,steps=8):
    if not isinstance(steps,int) or steps<1:
        raise ValueError("Expected a positive number of integration steps")
    rates=coefficients(s) if rates is None else rates
    i,O,e,w,M,n,a,b=s.T
    speed,beta,fast,slow,height,init,mix,plane=u.tanh().T
    radius=a*R
    c=x[:,27].sinh()
    if mode=="bstar":
        c=x[:,4].sinh()
    if blend:
        # Limit the influence of a discordant second drag estimate.
        other=x[:,27 if mode=="bstar" else 4].sinh()
        bound=.3*(1+c.abs())
        c=c+blend*(other-c).clamp(-bound,bound)
    scale=1+c.abs()
    if mode!="fixed":
        c=c+.25*mix*scale*x[:,29].sinh().clamp(-1,1)
    # dn in radians/day. Offset is the sign-reversed historical discrepancy.
    dn=(speed*(1+.03*c.abs())+init*.05*scale*x[:,33].sinh().clamp(-1,1))/radius
    dn=dn*velocity
    phase=n*0
    dt=d/steps
    H=55+15*height
    if atmosphere is not None:
        H=atmosphere
    fraction=1/(1+radius*e/H)
    def rhs(t,z):
        drop=2*radius*z/(3*n*1440)
        feedback=(drop*fraction/H).clamp(-.4,1.2)
        drag=.35*beta-.4*fast*torch.expm1(-t/1.2)-.5*slow*torch.expm1(-t/6)
        if log_density is not None:
            # Daily log ratios relative to epoch, interpolated at each ODE stage.
            day=t.floor().long()
            left,right=log_density.gather(1,torch.stack((day,day+1),1)).T
            drag=drag+torch.lerp(left,right,t-day)
        return 2*c/radius*(feedback+drag).exp()
    for k in range(steps):
        mid=dn+.5*dt*rhs(dt*k,dn)
        phase=phase+dt*mid
        dn=dn+dt*rhs(dt*(k+.5),mid)
    # Remove analytical secular drag before substituting integrated dynamics.
    r=list(rates)
    for j in (3,7,8,11,12,13):
        r[j]=0*n
    decay=1-(1+dn/(1440*n)).clamp(min=.5)**(-1/3)
    de=(-(1-fraction)*(2*decay-decay**2)).clamp(min=-e)
    dO=rates[3]*(1440*d)**2
    z=mean(s,d,r,(3*n*decay,phase,plane*d*2e-5,dO,-i.cos()*dO,de))
    return z,*decode(z)


@torch.no_grad()
def controls(x,fit):
    if fit["mode"]=="fixed":
        x=x.clone()
        x[:,29:]=0
    net=network()
    inputs=((x-x.new_tensor(fit["mu"]))/x.new_tensor(fit["sd"])).clamp(-4,4)
    us=[]
    for weights in fit["nets"]:
        net.load_state_dict({k:x.new_tensor(v) for k,v in weights.items()})
        us.append(net(inputs))
    return x,torch.stack(us).median(0).values


@torch.no_grad()
def predict(x,s,d,fit):
    x,u=controls(x,fit)
    return propagate(s,d,x,u,fit["mode"])


def forecast(pairs,days,weights=ROOT/"combined.json"):
    x,s=features([pairs])
    if not days or any(not .5<=d<=7.5 for d in days) or not 155<=R*(s[0,6]*(1-s[0,2])-1)<300:
        raise ValueError("Expected 0.5–7.5 days and 155 to below 300 km mean perigee")
    _,p,v,ok=predict(x.expand(len(days),-1),s.expand(len(days),-1),s.new_tensor(days),
                     json.loads(Path(weights).read_text()))
    return [dict(days=d,position_km=r if good else None,velocity_km_s=w if good else None,valid=good)
            for d,r,w,good in zip(days,p.tolist(),v.tolist(),ok.tolist())]
