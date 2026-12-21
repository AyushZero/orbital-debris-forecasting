"""Three continuous phase ODEs on common epochs. No test labels used in fitting."""
from research.triad_prepare import ROOT,YEARS,read,Path,lock,digest,np,torch,label,build,secular,Satrec,DAY,angle,tangent
from research.phase_study import distance,save_csv
from research.full_train import FAIL
from collections import Counter
from torch import nn
from functools import lru_cache

ARMS=("independent","numerical","hybrid")
SEEDS=(101,102,103)


def reconstructed(rec):
    sats=[Satrec.twoline2rv(*p) for p in rec["tle"]]
    s=sats[-1]
    t=np.array([(z.jdsatepoch-s.jdsatepoch)+(z.jdsatepochF-s.jdsatepochF) for z in sats])
    dr=[]
    for z,d in zip(sats,t):
        p,v=secular(s,d)
        q,_=secular(z,0.)
        dr.append(angle(p,tangent(p,v),q)*np.linalg.norm(p))
    # Estimate corrections to instantaneous phase rate and curvature about the last TLE.
    A=np.column_stack((t,t*t))
    w=np.exp(t/5)
    reg=np.diag([2.,.1])
    prior=np.array([0.,s.ndot*1440**2*s.a*s.radiusearthkm])
    for _ in range(3):
        beta=np.linalg.solve(A.T@(A*w[:,None])+reg,A.T@(w*dr)+reg@prior)
        e=dr-A@beta
        w=np.exp(t/5)/np.hypot(1,e/(.5+2*np.median(abs(e))))
    return [*map(float,beta),float(np.median(abs(e)))]


def collect(split):
    rows=[]
    for year in YEARS:
        recs={r["uid"]:r for r in read(ROOT/f"arcs-{year}.json") if r["split"]==split}
        initial={k:reconstructed(r) for k,r in recs.items()}
        for r in read(ROOT/f"geometry-{year}.json"):
            if r["split"]==split:
                rows.append(dict(r,init=initial[r["uid"]]))
    return rows


def check():
    rows=[r for y in YEARS for r in read(ROOT/f"arcs-{y}.json")]
    sets=[{r["id"] for r in rows if r["split"]==s} for s in ("train","validation","test")]
    assert sum(map(len,sets))==len(set.union(*sets))
    assert {r["event"] for r in rows if r["split"]=="test"}.isdisjoint(r["event"] for r in rows if r["split"]!="test")
    for f,sha in read(ROOT/"inputs.json").items():
        assert digest(Path(f))==sha


def tensors(rows,arm):
    def tensor(a):
        return torch.tensor(a,dtype=torch.double)
    anchor="sgp4" if arm=="hybrid" else arm
    tangent_key="nu" if arm=="numerical" else anchor+"u"
    x=tensor([r["x"]+np.arcsinh(r["init"]).clip(-7,7).tolist() for r in rows])
    b=tensor([[*r["base"],r["ndot"],r["energy"],*r["init"]] for r in rows])
    days=tensor([r["days"] for r in rows])
    p=tensor([r[anchor] for r in rows])
    u=tensor([r[tangent_key] for r in rows])
    return x,b,days,p,u


class Phase(nn.Module):
    def __init__(self,arm):
        super().__init__()
        self.arm=arm
        self.net=nn.Sequential(nn.Linear(88,40),nn.Tanh(),nn.Linear(40,20),nn.Tanh(),nn.Linear(20,5))
        nn.init.zeros_(self.net[-1].weight)
        nn.init.zeros_(self.net[-1].bias)
        n,w=np.polynomial.legendre.leggauss(16)
        self.register_buffer("nodes",torch.tensor(np.r_[(1+n)/2,1.]),persistent=False)
        self.register_buffer("weights",torch.tensor(np.r_[w/2,0.]),persistent=False)
        self.double()

    def forward(self,x,b,d):
        s,v,c,rho,axis,speed,nd,energy,drift,curv,mad=b.unbind(1)
        dv,bias,fast,slow,relax=self.net(x).tanh().unbind(1)
        t=d[:,None]*self.nodes
        rapid=-torch.expm1(-t/2)
        trend=-torch.expm1(-t/12)
        if self.arm=="hybrid":
            # Signed acceleration residual. Zero parameters reproduce standard SGP4.
            size=.04+.25*nd.abs().clamp(max=100)
            init=dv*(.25+size)
            accel=size[:,None]*(bias[:,None]+fast[:,None]*rapid+slow[:,None]*trend)
            offset=torch.zeros_like(d)
        else:
            # Robustly combine current catalogue derivative and history curvature.
            prior=torch.stack((nd,energy,curv if self.arm=="independent" else c)).median(0).values
            scale=(.6*nd+.4*prior).clamp(min=.00001)
            if self.arm=="independent":
                offset=torch.zeros_like(d)
                init=.1*drift+dv*(1+scale.clamp(max=20))
            else:
                offset=s
                init=v+dv*(1+3*scale.clamp(max=20))
            log_beta=bias[:,None] + .65*fast[:,None]*rapid+.65*slow[:,None]*trend
            response=1+(rho[:,None]-1)*torch.exp(-t/(3*relax.exp()[:,None]))
            # Orbital energy loss increases density. Bound extrapolation near decay.
            drop=4*scale*axis/(3*speed)
            feedback=(drop[:,None]*t/60).clamp(max=.85)
            accel=2*scale[:,None]*response*(log_beta+feedback).exp()
        shift=offset+init*d+d.square()*(accel*(1-self.nodes)*self.weights).sum(1)
        # Rates are relative to each anchor. Only physical arms supervise mean motion.
        delta=d*(accel*self.weights).sum(1)
        return shift,delta,accel[:,-1]


def valid(rows,arm):
    return [r for r in rows if r["sgp4" if arm=="hybrid" else arm] is not None]


def fit(train,arm,seed):
    rows=valid(train,arm)
    assert all(r["split"]=="train" for r in rows)
    torch.manual_seed(seed)
    model=Phase(arm)
    opt=torch.optim.AdamW(model.parameters(),lr=.002)
    rng=np.random.default_rng(seed)
    x,b,d,p,u=tensors(rows,arm)
    truth=torch.tensor([r["truth"] for r in rows],dtype=torch.double)
    target=torch.tensor([[r["rate"],r["accel"]] for r in rows],dtype=torch.double)
    counts=Counter(r["id"] for r in rows)
    w=torch.tensor([(1.8 if r["per"]<445 else 1)/counts[r["id"]]**.5 for r in rows],dtype=torch.double)
    w/=w.mean()
    for epoch in range(32):
        if epoch==23:
            opt.param_groups[0]["lr"]=.0005
        for i in np.array_split(rng.permutation(len(rows)),8):
            opt.zero_grad()
            z,rate,acc=model(x[i],b[i],d[i])
            err=distance(z,p[i],u[i],truth[i])
            loss=torch.log1p(err.square())+.008*err/(1+d[i])
            if arm!="hybrid":
                # TLE rate and acceleration proxies, never input as future features.
                aux=torch.stack((rate,acc),1)
                loss+=.1*(aux.asinh()-target[i].asinh()).abs().sum(1)
            else:
                raw=(p[i]-truth[i]).norm(dim=1)
                loss+=.4*torch.relu(torch.log1p(err)-torch.log1p(raw))
            (loss*w[i]).mean().backward()
            nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
            opt.step()
    return model.eval()


@lru_cache(None)
def load(arm):
    result=[]
    for weights in read(ROOT/(arm+".json")):
        model=Phase(arm)
        model.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in weights.items()})
        result.append(model.eval())
    return result


@torch.no_grad()
def predict(rows,arm):
    good=valid(rows,arm)
    if not good:
        return [None]*len(rows)
    x,b,d,p,u=tensors(good,arm)
    z=torch.stack([m(x,b,d)[0] for m in load(arm)]).mean(0)
    phi=(z/p.norm(dim=1))[:,None]
    positions=iter((p*phi.cos()+u*phi.sin()).tolist())
    return [next(positions) if r["sgp4" if arm=="hybrid" else arm] is not None else None for r in rows]


def predictions(rows):
    out=[dict(uid=r["uid"],id=r["id"],h=r["h"],event=r["event"],per=r["per"],sgp4=r["sgp4"],median=r["median"]) for r in rows]
    for arm in ARMS:
        for r,p in zip(out,predict(rows,arm)):
            r[arm]=p
    return out


def errors(out,rows):
    def err(p,y):
        return FAIL if p is None else float(np.linalg.norm(np.subtract(p,y)))
    scores=[]
    assert len(out)==len(rows)
    for r,t in zip(out,rows):
        assert (t["uid"],t["h"])==(r["uid"],r["h"])
        scores.append(dict(r,**{k:err(r[k],t["truth"]) for k in ("sgp4","median",*ARMS)}))
    return scores


def main():
    torch.set_num_threads(1)
    check()
    train=label(collect("train"))
    val=label(collect("validation"))
    sources=[Path(__file__),ROOT/"inputs.json",*[ROOT/f"geometry-{y}.json" for y in YEARS]]
    lock(ROOT/"train-plan.json",dict(seeds=list(SEEDS),files={str(p):digest(p) for p in sources}))
    for group in (train,val):
        print(group[0]["split"],len(group),len({r["id"] for r in group}),Counter((r["h"],r["per"]<445) for r in group),flush=True)
    for arm in ARMS:
        path=ROOT/(arm+".json")
        if not path.exists():
            models=[fit(train,arm,s) for s in SEEDS]
            lock(path,[{k:v.tolist() for k,v in m.state_dict().items()} for m in models])
        print(arm,flush=True)
    scores=errors(predictions(val),val)
    lock(ROOT/"validation.json",scores)
    save_csv(ROOT/"validation.csv",scores)
    for low in (True,False):
        for h in (1,3,7,30):
            group=[r for r in scores if r["h"]==h and (r["per"]<445)==low]
            print(low,h,len(group),np.round([np.median([r[k] for r in group]) for k in ("sgp4","median",*ARMS)],3))


if __name__=="__main__":
    main()
