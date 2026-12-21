"""Low-perigee neural acceleration corrections and a launch-partitioned model selector."""
from research.prop_fit import (ROOT as OLD,A,B,records,targets,read,lock,ARMS,SEEDS,estimate,
                               torch,nn,np,Satrec,reconstructed,error,FAIL,Counter,lru_cache)
from research.prop_epoch import estimate as epoch
from research.triad_prepare import secular,angle,tangent,observed
from research.triad_survival import prefix
from research.delft_inventory import ROOT,RAW,csv
from research.prop_arcs import rank
from research.delft_density import forecast

OPTIONS=("sgp4",*ARMS)
METHODS=("sgp4",*["old_"+m for m in ARMS],*ARMS,"adaptive")


def joint(sats):
    """Fit along-track position, velocity and half acceleration in km and days."""
    s=sats[-1]
    a=s.a*s.radiusearthkm
    t=np.array([(z.jdsatepoch-s.jdsatepoch)+(z.jdsatepochF-s.jdsatepochF) for z in sats])
    assert t[-1]==0 and np.all(np.diff(t)>0)
    obs=[]
    for z,d in zip(sats,t):
        p,v=secular(s,d)
        q,_=secular(z,0.)
        obs.append([angle(p,tangent(p,v),q)*np.linalg.norm(p),(z.no_kozai-s.no_kozai)*1440*a])
    H=np.vstack([np.column_stack((np.ones_like(t),t,t*t)),np.column_stack((0*t,np.ones_like(t),2*t))])
    y=np.array(obs).T.ravel()
    nd=s.ndot*1440**2*a
    reg=np.diag([4.,1.,.2])
    w0=np.tile(np.exp(t/2),2)
    w=w0
    for _ in range(4):
        beta=np.linalg.solve(H.T@(w[:,None]*H)+reg,H.T@(w*y)+reg@[0,0,nd])
        res=y-H@beta
        w=w0/np.hypot(1,res/(.5+np.median(abs(res))))
    return [beta[0],beta[1],(beta[2]-nd)/(1+abs(nd)),np.median(abs(res))]


@lru_cache(None)
def survival():
    net=nn.Sequential(nn.Linear(8,16),nn.Tanh(),nn.Linear(16,2)).double()
    net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in read(A/"survival-net.json").items()})
    return net.eval()


@torch.no_grad()
def context(rec):
    x,prior=prefix(rec)
    delta,width=survival()(torch.tensor(x,dtype=torch.double))
    tau=np.exp(np.clip(prior+delta.item(),-3,12))
    scale=.15+nn.functional.softplus(width).item()
    sats=[Satrec.twoline2rv(*p) for p in rec["tle"]]
    s=sats[-1]
    b=int(observed(s)[0]//10800)
    return [*x,*np.arcsinh(joint(sats)),forecast(b),forecast(b-4),np.log(tau),scale]


def setup(rows,arcs):
    cache={}
    for r in rows:
        key=r["uid"]
        if key not in cache:
            cache[key]=context(arcs[key])
        r["ctx"]=cache[key]
    for m in ARMS:
        if m=="hybrid":
            batch=rows*2 if sum(r["sgp4"] is not None for r in rows)==1 else rows
            pts=estimate(batch,m)
        else:
            pts=epoch(rows,m)
        for r,p in zip(rows,pts):
            r["old_"+m]=p if p is not None and np.isfinite(p).all() else None


def inputs(r):
    d=r["days"]
    nd=r["ndot"]
    return [*r["ctx"],np.log(d),np.log(d)-r["ctx"][-2],
            (r["energy"]-nd)/(1+abs(nd)),*np.arcsinh(r["init"]),*r["x"][61:67]]


def matrix(rows,m):
    anchor="sgp4" if m=="hybrid" else m
    p=np.array([r["old_"+m] for r in rows])
    normal=np.cross([r[anchor] for r in rows],[r["nu" if m=="numerical" else anchor+"u"] for r in rows])
    u=np.cross(normal/np.linalg.norm(normal,axis=1,keepdims=True),p)
    d=np.array([r["days"] for r in rows])
    tau=np.exp([r["ctx"][-2] for r in rows])
    rate=np.clip([abs(r["ndot"]) for r in rows],.1,500)
    # Closed-form double integral of 1-exp(-t/tau) for a bounded terminal drag response.
    terminal=.5*d*d-tau*(d+tau*np.expm1(-d/tau))
    basis=np.column_stack([.5*d**0,d*(1+.02*rate),.16*rate*d*d,.65*rate*terminal])
    return tuple(torch.tensor(a,dtype=torch.double) for a in (np.array(list(map(inputs,rows))),basis,p,u))


def predict(net,x,basis,p,u):
    phase=(net(x).tanh()*basis).sum(1,keepdim=True)/p.norm(dim=1,keepdim=True)
    return p*phase.cos()+u*phase.sin()


def network(size):
    return nn.Sequential(nn.Linear(size,16),nn.Tanh(),nn.Linear(16,4)).double()


def fit_arm(rows,m):
    rows=[r for r in rows if r["old_"+m] is not None]
    x,b,p,u=matrix(rows,m)
    mean,std=x.mean(0),x.std(0).clamp(min=.01)
    x=((x-mean)/std).clamp(-4,4)
    y=torch.tensor([r["truth"] for r in rows],dtype=torch.double)
    counts=Counter(r["id"] for r in rows)
    w=torch.tensor([(3 if r["per"]<300 else 1)/counts[r["id"]]**.5 for r in rows])
    states=[]
    for seed in SEEDS:
        torch.manual_seed(seed)
        model=network(x.shape[1])
        nn.init.zeros_(model[-1].weight)
        nn.init.zeros_(model[-1].bias)
        opt=torch.optim.AdamW(model.parameters(),lr=.004)
        for step in range(85):
            opt.zero_grad()
            dist=(predict(model,x,b,p,u)-y).norm(dim=1)
            loss=(w*(torch.log1p(dist)+.08*dist/(1+b[:,2]))).mean()
            loss.backward()
            opt.step()
        states.append({k:v.tolist() for k,v in model.state_dict().items()})
    return mean.tolist(),std.tolist(),states


@torch.no_grad()
def apply(rows,m,params):
    for r in rows:
        if r["old_"+m] is None:
            r[m]=None
    good=[r for r in rows if r["old_"+m] is not None]
    if not good:
        return
    x,b,p,u=matrix(good,m)
    mu,sd,states=params
    x=((x-x.new_tensor(mu))/x.new_tensor(sd)).clamp(-4,4)
    pts=[]
    for state in states:
        model=network(x.shape[1])
        model.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in state.items()})
        pts.append(predict(model,x,b,p,u))
    pts=torch.stack(pts,1)
    i=torch.cdist(pts,pts).sum(-1).argmin(1)
    for r,v in zip(good,pts[torch.arange(len(i)),i].tolist()):
        r[m]=v


def gate_x(r):
    return [*inputs(r),*[np.log1p(error(r[m],r["sgp4"])) if r["sgp4"] is not None else 0 for m in ARMS]]


def gate_fit(rows):
    X=np.array(list(map(gate_x,rows)))
    mu,sd=X.mean(0),X.std(0).clip(.01)
    x=np.column_stack((np.ones(len(X)),((X-mu)/sd).clip(-4,4)))
    e=np.log1p([[error(r[m],r["truth"]) for m in OPTIONS] for r in rows])
    y=(e-e[:,:1]).clip(-1,1)
    coef=np.linalg.solve(x.T@x+50*np.eye(x.shape[1]),x.T@y)
    return mu.tolist(),sd.tolist(),coef.tolist()


def choose(r,gate):
    mu,sd,coef=map(np.array,gate)
    loss=np.r_[1,((gate_x(r)-mu)/sd).clip(-4,4)]@coef
    return min((m for m in OPTIONS if r[m] is not None),key=lambda m:loss[OPTIONS.index(m)])


def train():
    with (RAW/"satcat.csv").open(encoding="utf-8-sig") as f:
        group={r["NORAD_CAT_ID"]:r["INTLDES"][:8] for r in csv.DictReader(f)}
    arcs={r["uid"]:r for folder in (A,B,OLD) for path in folder.glob("arcs-*.json") for r in read(path) if r["split"]=="train"}
    rows=targets([r for r in records("train") if r["per"]<450])
    setup(rows,arcs)
    fit=[r for r in rows if rank("gate/"+group[r["id"]])%4]
    gate=[r for r in rows if not rank("gate/"+group[r["id"]])%4]
    print("fit / selector",len(fit),len(gate),flush=True)
    params={}
    for m in ARMS:
        params[m]=fit_arm(fit,m)
        apply(gate,m,params[m])
    params["gate"]=gate_fit(gate)
    lock(ROOT/"models.json",params)


if __name__=="__main__":
    torch.set_num_threads(1)
    train()


