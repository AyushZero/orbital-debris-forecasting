"""Reduced orbital decay and effective area dynamics. No catalogue drag inputs."""
from research.energy_fit import (ROOT as OLD,read,lock,np,torch,nn,pack,distance,FAIL,Orbit,
                                 fit as train_control,positions,SEEDS,SOURCES,Counter,Path,
                                 error,summarize,digest,save_csv)
from research.decay_inventory import ROOT
from research.energy_prepare import features

ACCIDENT={"cosmos2251","iridium","1993-036","1997-051"}
ARMS=("constant","decay","variable")


def feedback(t,forcing,rate):
    # da_loss/dt = rate * forcing * exp(a_loss/H). Integrate exp(-a_loss/H)
    # first. A smooth lower bound avoids a singularity near the survival limit.
    dt=torch.diff(t,dim=1,prepend=torch.zeros_like(t[:,:1]))
    prev=torch.cat((forcing[:,:1],forcing[:,:-1]),dim=1)
    exposure=torch.cumsum(.5*(prev+forcing)*dt,dim=1)*rate[:,None]
    return 1/(.15+torch.nn.functional.softplus(.85-exposure,beta=12))


class Decay(Orbit):
    def __init__(self,arm):
        super().__init__(arm)
        self.head[-1]=nn.Linear(24,9,dtype=torch.double)
        nn.init.zeros_(self.head[-1].weight)
        nn.init.zeros_(self.head[-1].bias)

    def dynamics(self,x,d,base):
        s,v,c,rate,axis,speed=base.unbind(1)
        dv,bias,relax,height,a,b,period,fast,slow=self.head(x).tanh().unbind(1)
        t=d[:,None]*self.nodes
        logarea=bias[:,None]*1.25
        if self.arm=="variable":
            # Bounded modulation of orbit-averaged area, not a measured attitude.
            angle=2*np.pi*t/(8*torch.exp(period[:,None]))
            osc=a[:,None]*angle.sin()+b[:,None]*(angle.cos()-1)
            logarea=logarea+.35*osc*torch.exp(-t/14)-fast[:,None]*torch.expm1(-t/3)-slow[:,None]*torch.expm1(-t/20)
        forcing=logarea.exp()*(1+(rate[:,None]-1)*torch.exp(-t/(3*relax.exp()[:,None])))
        drop=4*c*axis/(3*speed)
        if self.arm=="constant":
            response=torch.exp((drop[:,None]*t/65).clamp(max=.7))
        else:
            response=feedback(t,forcing,drop/(60+25*height))
        initial=v+dv*(1+2*c.clamp(max=15))
        return s,initial,2*c[:,None]*forcing*response,logarea


def train(rows,arm,seed):
    assert all(r["split"]=="train" and r["cloud"] not in ACCIDENT for r in rows)
    if arm=="control":
        return train_control(rows,"energy",seed)
    rows=[r for r in rows if r["x"][0]<.2]
    x,d,b,p,u,y=pack(rows)
    torch.manual_seed(seed)
    net=Decay(arm)
    opt=torch.optim.AdamW(net.parameters(),lr=.002)
    rng=np.random.default_rng(seed)
    counts=Counter(r["id"] for r in rows)
    w=torch.tensor([counts[r["id"]]**-.5 for r in rows],dtype=torch.double)
    w*=torch.where(x[:,0]<-.62,3.,1.)*torch.where(d<10,1.5,1.)
    w/=w.mean()
    for epoch in range(32):
        if epoch==23:
            opt.param_groups[0]["lr"]=.0006
        for i in np.array_split(rng.permutation(len(rows)),8):
            opt.zero_grad()
            pred=net(x[i],d[i],b[i])
            e=distance(pred,p[i],u[i],y[i])
            loss=(w[i]*(torch.log1p(e.square())+.02*e/d[i]**1.5)).mean()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
    return net.eval()


def load(arm):
    models=[]
    for state in read(ROOT/(arm+".json")):
        net=Orbit("energy") if arm=="control" else Decay(arm)
        net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in state.items()})
        models.append(net.eval())
    return models


@torch.no_grad()
def predict(rows,arm):
    control=load("control")
    if arm=="control":
        return positions(rows,control)
    x,d,b,p,u=pack(rows,False)
    def average(models):
        return torch.stack([m(x,d,b) for m in models]).mean(0)
    # Smooth transition from full specialist at 445 km to control at 600 km.
    blend=(-x[:,0]/.62).clamp(0,1)
    shift=average(control)*(1-blend)+average(load(arm))*blend
    angle=(shift/p.norm(dim=1))[:,None]
    return (p*angle.cos()+u*angle.sin()).tolist()


def forecast(history,days):
    rows=features(np.asarray(history,dtype=float),days)
    if any(r["p"] is None for r in rows):
        raise ValueError("Gravity reference outside the LEO domain")
    return predict(rows,read(ROOT/"choice.json")["arm"])


def development():
    rows=[r for f in SOURCES for r in read(OLD/(f+".json")) if r["cloud"] not in ACCIDENT]
    trainset=[r for r in rows if r["split"]=="train"]
    val=[r for r in rows if r["split"]=="validation"]
    assert set(r["id"] for r in trainset).isdisjoint(r["id"] for r in val)
    return trainset,val


def main():
    torch.set_num_threads(1)
    trainset,val=development()
    print(len(trainset),len(val),sum(r["x"][0]<-.62 for r in trainset),flush=True)
    sources=[Path(__file__),*[OLD/(f+".json") for f in SOURCES]]
    lock(ROOT/"plan.json",dict(files={str(p):digest(p) for p in sources},seeds=list(SEEDS)))
    scores=[dict(id=r["id"],h=r["h"],per=600+250*r["x"][0],origin=r["origin"],
                 sgp4=error(r["sgp4"],r["truth"])) for r in val]
    low=[r for r in scores if r["per"]<445]
    quality={}
    for arm in ("control",*ARMS):
        path=ROOT/(arm+".json")
        if not path.exists():
            models=[train(trainset,arm,s) for s in SEEDS]
            lock(path,[{k:v.tolist() for k,v in m.state_dict().items()} for m in models])
        for r,p,t in zip(scores,predict(val,arm),val):
            r[arm]=error(p,t["truth"])
        def metric(h):
            e=[r[arm] for r in low if r["h"]==h]
            return np.log([np.median(e),np.mean(e),np.quantile(e,.9)])@[.5,.25,.25]
        quality[arm]=float((metric(7)+metric(30))/2)
        print(arm,quality[arm],flush=True)
    best=min(ARMS,key=quality.get)
    lock(ROOT/"choice.json",dict(arm=best,validation=quality))
    save_csv(ROOT/"validation.csv",scores)
    summarize(low,("sgp4","control",*ARMS))


if __name__=="__main__":
    main()
