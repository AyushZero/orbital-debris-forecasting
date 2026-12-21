"""Jointly fit initial phase rate and neural drag through quadrature."""
from research.energy_prepare import ROOT,read,lock,features,np,torch,Counter,Path,digest
from research.dynamic_fit import Continuous,nn,pack,distance,FAIL
from research.cartesian_fit import nets
from research.phase_study import save_csv

SOURCES=("train","validation","legacy","modern","later","original")
ARMS=("drag","energy","weather","anchored")
SEEDS=(71,72,73)


class Orbit(Continuous):
    def __init__(self,arm):
        super().__init__()
        self.arm=arm
        self.head=nn.Sequential(nn.Linear(67,48),nn.Tanh(),nn.Linear(48,24),nn.Tanh(),nn.Linear(24,6)).double()
        nn.init.zeros_(self.head[-1].weight)
        nn.init.zeros_(self.head[-1].bias)

    def dynamics(self,x,d,base):
        s,v,c,rate,axis,speed=base.unbind(1)
        use_weather=self.arm in ("weather","anchored")
        inputs=x if use_weather else torch.cat((x[:,:61],torch.zeros_like(x[:,61:])),1)
        dv,db,fast,slow,relax,cycle=self.head(inputs).tanh().unbind(1)
        t=d[:,None]*self.nodes
        # Bounded velocity adjustment in km/day, reduced for weak drag.
        initial=v if self.arm=="drag" else v+dv*(.65+1.5*c.clamp(max=10))
        if self.arm=="anchored":
            # Independent energy slopes constrain the curvature in the phase fit.
            # Three time scales, with agreement-dependent shrinkage.
            adjustments=x[:,[43,48,53]].sinh()*(.2+c[:,None])
            center=adjustments.median(dim=1).values
            spread=(adjustments-center[:,None]).abs().mean(1)
            limit=.35+c.clamp(max=6)
            initial=v+limit*(center/(limit+spread)).tanh()+.5*(initial-v)
        log_beta=1.2*db[:,None]-fast[:,None]*torch.expm1(-t/3)-slow[:,None]*torch.expm1(-t/20)
        density=1+(rate[:,None]-1)*torch.exp(-t/(3*relax.exp()[:,None]))
        if use_weather:
            # Learn a bounded 27-day modulation from prior observations only.
            density=density*torch.exp(.3*cycle[:,None]*torch.sin(t*(2*np.pi/27)))
        feedback=(4*c*axis/(3*speed))[:,None]*t/65
        accel=2*c[:,None]*density*(log_beta+feedback.clamp(max=.7)).exp()
        return s,initial,accel,log_beta


def fit(rows,arm,seed,epochs=36):
    assert all(r["split"]=="train" for r in rows)
    torch.manual_seed(seed)
    model=Orbit(arm)
    optimizer=torch.optim.AdamW(model.parameters(),lr=.003)
    rng=np.random.default_rng(seed)
    x,d,b,p,u,y=pack(rows)
    counts=Counter(r["id"] for r in rows)
    w=torch.tensor([counts[r["id"]]**-.5 for r in rows],dtype=torch.double)
    w*=torch.where(d<10,1.5,1.)*torch.where(x[:,0]<-.62,1.6,1.)
    w/=w.mean()
    for epoch in range(epochs):
        if epoch==26:
            optimizer.param_groups[0]["lr"]=.0008
        for i in np.array_split(rng.permutation(len(rows)),12):
            optimizer.zero_grad()
            shift=model(x[i],d[i],b[i])
            err=distance(shift,p[i],u[i],y[i])
            loss=(w[i]*(torch.log1p(err.square())+.025*err/d[i]**1.5)).mean()
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
            optimizer.step()
    return model.eval()


def load(path):
    saved=read(path)
    models=[]
    for weights in saved["weights"]:
        model=Orbit(saved["arm"])
        model.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in weights.items()})
        models.append(model.eval())
    return models


@torch.no_grad()
def positions(rows,models,old=False):
    good=[r for r in rows if r["p"] is not None]
    if not good:
        return [None]*len(rows)
    x,d,b,p,u=pack(good,False)
    shift=torch.stack([m(x[:,:41] if old else x,d,b) for m in models]).mean(0)
    angle=(shift/p.norm(dim=1))[:,None]
    result=iter((p*angle.cos()+u*angle.sin()).tolist())
    return [next(result) if r["p"] is not None else None for r in rows]


def forecast(history,days,path=ROOT/"selected.json"):
    return positions(features(np.asarray(history,dtype=float),days),load(path))


def error(p,q):
    return FAIL if p is None else float(np.linalg.norm(np.subtract(p,q)))


def summarize(rows,names):
    for h in (7,30):
        group=[r for r in rows if r["h"]==h]
        print(h,len(group),flush=True)
        for name in names:
            e=np.array([r[name] for r in group])
            print(name,np.round([np.median(e),e.mean(),np.quantile(e,.9),sum(e==FAIL),
                                 sum(e<[r["sgp4"] for r in group])],3),flush=True)


def objective(scores,name):
    # Balance historical and modern validation populations, then horizons.
    costs=[]
    for panel in ("historical","modern"):
        for h in (7,30):
            g=[r for r in scores if r["panel"]==panel and r["h"]==h]
            def metrics(m):
                e=np.array([r[m] for r in g])
                return np.array([np.median(e),np.mean(e),np.quantile(e,.9)])
            costs.append(np.log(metrics(name)/metrics("phase"))@[.55,.2,.25])
    return float(np.mean(costs))


def main():
    torch.set_num_threads(1)
    train=[]
    val=[]
    for source in SOURCES:
        for r in read(ROOT/(source+".json")):
            if r["split"]=="train":
                train.append(r)
            else:
                assert r["split"]=="validation"
                val.append(dict(r,panel="historical" if source=="validation" else "modern"))
    assert set(r["id"] for r in train).isdisjoint(r["id"] for r in val)
    assert all(r["p"] is not None for r in train)
    print("training",len(train),"validation",len(val),flush=True)
    paths=[Path(__file__),ROOT/"features-v2.json",*[ROOT/(f+".json") for f in SOURCES]]
    lock(ROOT/"plan.json",dict(arms=list(ARMS),seeds=list(SEEDS),files={str(p):digest(p) for p in paths}))
    scores=[dict(id=r["id"],cloud=r["cloud"],origin=r["origin"],h=r["h"],panel=r["panel"],
                 per=600+250*r["x"][0],sgp4=error(r["sgp4"],r["truth"])) for r in val]
    for arm in ("phase",*ARMS):
        if arm=="phase":
            models=nets()
        else:
            path=ROOT/(arm+".json")
            if not path.exists():
                models=[fit(train,arm,seed) for seed in SEEDS]
                lock(path,dict(arm=arm,weights=[{k:v.tolist() for k,v in m.state_dict().items()} for m in models]))
            models=load(path)
        for row,p,r in zip(scores,positions(val,models,arm=="phase"),val):
            row[arm]=error(p,r["truth"])
        print(arm,objective(scores,arm),flush=True)
    selected=min(ARMS,key=lambda m:objective(scores,m))
    print("selected",selected)
    lock(ROOT/"selected.json",read(ROOT/(selected+".json")))
    lock(ROOT/"validation-errors.json",scores)
    save_csv(ROOT/"validation-errors.csv",scores)
    for panel in ("historical","modern"):
        print(panel)
        summarize([r for r in scores if r["panel"]==panel],["sgp4","phase",*ARMS])


if __name__=="__main__":
    main()
