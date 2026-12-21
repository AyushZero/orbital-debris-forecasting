"""Specialists for low perigees, solar response and differentiable orbital elements."""
from research.prop_arcs import ROOT,YEARS,read,lock,Path,Satrec,Counter
from research.triad_fit import (collect,reconstructed,torch,np,nn,tensors,SEEDS,FAIL,digest,save_csv,load as prior)
from research.triad_prepare import observed,transform
from research.prop_dsgp import orbit,elements,frame,benchmark
from research.triad_periodic import correct
from research.energy_fit import error
from functools import lru_cache

A=ROOT.parent/"triad-v1"
B=ROOT.parent/"triad-low-v1"
ARMS=("independent","numerical","hybrid")


def records(split):
    rows=[]
    for folder in (A,B,ROOT):
        if split=="test" and folder!=ROOT:
            continue
        for f in sorted(folder.glob("arcs-*.json")):
            year=f.stem.split("-")[1]
            arcs={r["uid"]:r for r in read(f) if r["split"]==split}
            initial={k:reconstructed(r) for k,r in arcs.items()}
            for r in read(folder/f"geometry-{year}.json"):
                if r["split"]==split and (r["per"]<600 or folder==ROOT):
                    rec=arcs[r["uid"]]
                    rows.append(dict(r,init=initial[r["uid"]],pair=rec["tle"][-1],source=folder.name))
    return rows


def targets(rows):
    @lru_cache(None)
    def labels(source,year):
        return read(ROOT.parent/source/f"labels-{year}.json")
    sats=[Satrec.twoline2rv(*labels(r["source"],r["year"])[r["uid"]][str(r["h"])]) for r in rows]
    teme=[observed(s) for s in sats]
    for s,t,r,z in zip(sats,transform(teme),rows,teme):
        assert abs(t[0]-r["epoch"])<1.e-4 and str(s.satnum)==r["id"]
        r.update(truth=(t[1:4]/1000).tolist(),teme=list(z[1:4]),
                 drift=(s.no_kozai-r["n"])*1440*r["axis"],acc=s.ndot*1440**2*r["axis"]*2)
    return rows


class Specialist(nn.Module):
    def __init__(self,arm):
        super().__init__()
        self.arm=arm
        self.layers=nn.Sequential(nn.Linear(88,24),nn.Tanh(),nn.Linear(24,6))
        # Past weather and orbital changes drive a density multiplier. Effective drag
        # is observable, while area and neutral density cannot be uniquely separated.
        self.atmosphere=nn.Sequential(nn.Linear(17,12),nn.Tanh(),nn.Linear(12,2))
        for m in (self.layers,self.atmosphere):
            nn.init.zeros_(m[-1].weight)
            nn.init.zeros_(m[-1].bias)
        n,w=np.polynomial.legendre.leggauss(12)
        self.register_buffer("u",torch.tensor(np.r_[(1+n)/2,1.]),persistent=False)
        self.register_buffer("w",torch.tensor(np.r_[w/2,0.]),persistent=False)
        self.double()

    def forward(self,x,b,d,p,tangent,elem):
        s,v,c,ratio,axis,speed,nd,energy,drift,curve,mad=b.unbind(1)
        g=((-.8-x[:,0])/.4).clamp(0,1)
        dv,dm,beta,transient,slow,alt=self.layers(x).tanh().unbind(1)
        w=torch.cat((x[:,:2],x[:,24:29],x[:,61:67],x[:,71:75]),1)
        weather,delay=self.atmosphere(w).tanh().unbind(1)
        t=d[:,None]*self.u
        response=-torch.expm1(-t/(2.5*delay.exp()[:,None]))
        log_rho=.45*weather[:,None]*response+.35*(g*alt)[:,None]*(-torch.expm1(-t/6))
        shape=transient[:,None]*(-torch.expm1(-t/2))+slow[:,None]*(-torch.expm1(-t/15))
        speed_scale=.15+.05*nd.abs().clamp(max=300)
        if self.arm=="hybrid":
            # Correct B*, mean motion and mean anomaly before SGP4 initialization.
            corr=torch.stack((.2*beta,speed_scale*dv,.35*dm),1)
            pv=orbit(elem,d,corr)
            p=pv[:,0]
            normal=torch.linalg.cross(p,pv[:,1])
            tangent=torch.linalg.cross(normal/normal.norm(dim=1,keepdim=True),p)
            accel=(.03+nd.abs().clamp(max=500))[:,None]*(.08*shape+.25*log_rho)
            shift=d.square()*(accel*(1-self.u)*self.w).sum(1)
        else:
            est=torch.stack((nd,energy,curve if self.arm=="independent" else c)).median(0).values
            base=(.8*nd+.2*est).clamp(min=.0001)
            # Denser air increases energy loss as the orbit shrinks.
            drop=4*base*axis/(3*speed)
            col=(drop[:,None]*t/(55+15*alt[:,None])).clamp(max=1.1)
            change=log_rho+.65*beta[:,None]+.6*shape+col
            accel=2*base[:,None]*change.exp()
            if self.arm=="independent":
                initial=(.1*drift+dv*(2+speed_scale))
                offset=dm*2
            else:
                initial=v+dv*(1+2*base.clamp(max=30))
                offset=s+dm
            shift=offset+initial*d+d.square()*(accel*(1-self.u)*self.w).sum(1)
        phi=(shift/p.norm(dim=1))[:,None]
        return p*phi.cos()+tangent*phi.sin(),d*(accel*self.w).sum(1),accel[:,-1]


def batch(rows,arm):
    x,b,d,p,u=tensors(rows,arm)
    e=torch.tensor([elements(r["pair"]) for r in rows],dtype=torch.double)
    return x,b,d,p,u,e


def train(rows,arm,seed):
    assert all(r["split"]=="train" for r in rows)
    trainset=[r for r in rows if r["per"]<450 and (arm!="hybrid" or r["sgp4"] is not None)]
    torch.manual_seed(seed)
    net=Specialist(arm)
    args=batch(trainset,arm)
    truth=torch.tensor([r["teme" if arm=="hybrid" else "truth"] for r in trainset],dtype=torch.double)
    target=torch.tensor([[r["drift"],r["acc"]] for r in trainset],dtype=torch.double)
    counts=Counter(r["id"] for r in trainset)
    w=torch.tensor([(3 if r["per"]<300 else 1)/counts[r["id"]]**.5 for r in trainset],dtype=torch.double)
    w/=w.mean()
    rng=np.random.default_rng(seed)
    opt=torch.optim.AdamW(net.parameters(),lr=.0015)
    for epoch in range(20):
        if epoch==14:
            opt.param_groups[0]["lr"]=.0004
        for i in np.array_split(rng.permutation(len(trainset)),5):
            opt.zero_grad()
            est,v,a=net(*(t[i] for t in args))
            err=(est-truth[i]).norm(dim=1)
            loss=torch.log1p(err.square())+.005*err/(1+args[2][i])
            if arm!="hybrid":
                loss+=.12*(torch.stack((v,a),1).asinh()-target[i].asinh()).abs().sum(1)
            else:
                raw=torch.tensor([error(trainset[j]["sgp4"],trainset[j]["truth"]) for j in i])
                loss+=.5*torch.relu(torch.log1p(err)-torch.log1p(raw))
            (loss*w[i]).mean().backward()
            nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
    return net.eval()


@lru_cache(None)
def models(arm):
    result=[]
    for state in read(ROOT/(arm+".json")):
        model=Specialist(arm)
        model.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in state.items()})
        result.append(model.eval())
    return result


@torch.no_grad()
def estimate(rows,arm):
    good=[r for r in rows if arm!="hybrid" or r["sgp4"] is not None]
    if not good:
        return [None]*len(rows)
    args=batch(good,arm)
    # Use the medoid in 3D so wrapped trajectories never average inside Earth.
    points=torch.stack([m(*args)[0] for m in models(arm)],1)
    cost=torch.cdist(points,points).sum(-1)
    p=points[torch.arange(len(points)),cost.argmin(-1)]
    if arm=="hybrid":
        it=iter(frame(good,p))
        return [next(it) if r["sgp4"] is not None else None for r in rows]
    if arm=="independent":
        return [correct(r,z,Satrec.twoline2rv(*r["pair"])) for r,z in zip(rows,p.tolist())]
    return p.tolist()


def main():
    torch.set_num_threads(1)
    rows=targets(records("train"))
    val=targets(records("validation"))
    assert not {r["id"] for r in rows}&{r["id"] for r in val}
    print("train",len(rows),"validation",len(val),flush=True)
    files=[Path(__file__),Path("research/prop_dsgp.py"),ROOT/"inputs.json",ROOT/"esa.pth"]
    lock(ROOT/"train-plan.json",dict(seeds=list(SEEDS),files={str(f):digest(f) for f in files}))
    for arm in ARMS:
        path=ROOT/(arm+".json")
        if not path.exists():
            trained=[train(rows,arm,seed) for seed in SEEDS]
            lock(path,[{k:v.tolist() for k,v in m.state_dict().items()} for m in trained])
        print(arm,flush=True)
    scores=[dict(id=r["id"],uid=r["uid"],h=r["h"],per=r["per"],sgp4=error(r["sgp4"],r["truth"])) for r in val]
    for arm in ARMS:
        for row,p,r in zip(scores,estimate(val,arm),val):
            row[arm]=error(p,r["truth"])
    lock(ROOT/"validation.json",scores)
    save_csv(ROOT/"validation.csv",scores)
    for h in (1,3,7,30):
        group=[r for r in scores if r["per"]<300 and r["h"]==h]
        print(h,len(group),np.median([[r[m] for m in ("sgp4",*ARMS)] for r in group],axis=0))


if __name__=="__main__":
    main()
