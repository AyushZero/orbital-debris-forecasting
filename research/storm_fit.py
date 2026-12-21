"""Integrated drag transients and initial phase-rate correction, selected on validation only."""
from research.storm_features import (development,torch,nn,np,ARMS,ROOT,lock,read,error,SEEDS)
from research.triad_fit import save_csv
H=(1,3,7,30)


def matrix(rows,m):
    x=np.array([[*r["ctx"],*r["extra"],np.log(r["days"]),np.log(r["days"])-r["ctx"][-2]] for r in rows])
    p=np.array([r["old_"+m] for r in rows])
    u=np.cross([r["normal_"+m] for r in rows],p)
    d=np.array([r["days"] for r in rows])
    nd=np.clip([abs(r["ndot"]) for r in rows],.15,600)
    # Exact convolution with d-t of decaying storm and growing effective area terms.
    storm=np.array([r["extra"][-2] for r in rows])
    relax=d+np.expm1(-d)
    grow=.5*d*d-3*(d+3*np.expm1(-d/3))
    scale=np.column_stack([np.full_like(d,.6),d*(1+.03*nd),.18*nd*d*d,
                           .5*nd*grow,.6*nd*storm*relax])
    return tuple(torch.as_tensor(a,dtype=torch.double) for a in (x,p,u,scale))


def net(n):
    return nn.Sequential(nn.Linear(n,20),nn.Tanh(),nn.Linear(20,5)).double()


def rotate(p,u,z):
    phi=z[:,None]/p.norm(dim=1,keepdim=True)
    return p*phi.cos()+u*phi.sin()


def fit(rows,m):
    assert all(r["split"]=="train" for r in rows)
    good=[r for r in rows if r["old_"+m] is not None]
    x,p,u,b=matrix(good,m)
    mu,sd=x.mean(0),x.std(0).clamp(min=.01)
    x=((x-mu)/sd).clamp(-4,4)
    y=torch.tensor([r["truth"] for r in good],dtype=torch.double)
    w=torch.tensor([(2 if r["per"]<300 else 1)*(1.5 if r["h"]==1 else 1) for r in good])
    states=[]
    for seed in SEEDS:
        torch.manual_seed(seed)
        model=net(x.shape[1])
        nn.init.zeros_(model[-1].weight)
        nn.init.zeros_(model[-1].bias)
        opt=torch.optim.AdamW(model.parameters(),lr=.003)
        for i in range(100):
            opt.zero_grad()
            c=model(x).tanh()
            z=(c*b).sum(1)
            dist=(rotate(p,u,z)-y).norm(dim=1)
            loss=(w*(dist.log1p()+.08*dist/(1+b[:,2]))).mean()+.05*c.square().mean()
            loss.backward()
            opt.step()
        states.append({k:v.tolist() for k,v in model.state_dict().items()})
    return [mu.tolist(),sd.tolist(),states]


@torch.no_grad()
def candidates(rows,m,params):
    good=[r for r in rows if r["old_"+m] is not None]
    for r in rows:
        r["storm_"+m]=None
    if not good:
        return
    x,p,u,b=matrix(good,m)
    mu,sd,states=params
    x=((x-x.new_tensor(mu))/x.new_tensor(sd)).clamp(-4,4)
    shifts=[]
    for state in states:
        model=net(x.shape[1])
        model.load_state_dict({k:x.new_tensor(v) for k,v in state.items()})
        shifts.append((model(x).tanh()*b).sum(1))
    z=torch.stack(shifts).median(0).values
    for r,v in zip(good,rotate(p,u,z).tolist()):
        r["storm_"+m]=v


def select(val,m):
    assert all(r["split"]=="validation" for r in val)
    choice={}
    for h in H:
        group=[r for r in val if r["h"]==h]
        losses={}
        for prefix in ("old_","delft_","storm_"):
            e=np.array([error(r[prefix+m],r["truth"]) for r in group])
            losses[prefix]=float(np.mean(np.log1p(e))+.25*np.log1p(np.median(e)))
        choice[str(h)]=min(losses,key=losses.get)
        print(m,h,choice[str(h)],np.round(list(losses.values()),3))
    return choice


def components(rows):
    out=[]
    for r in rows:
        n=np.array(r["normal_numerical"])
        p=np.array(r["old_numerical"])
        u=np.cross(n,p)
        q=np.array(r["truth"])
        for prefix in ("old_","delft_","storm_"):
            v=np.array(r[prefix+"numerical"])
            out.append(dict(h=r["h"],model=prefix,storm=r["extra"][-2]>0,
                            along=abs(np.arctan2(q@np.cross(n,v),q@v))*np.linalg.norm(q),
                            cross=abs(q@n),radial=abs(np.linalg.norm(q)-np.linalg.norm(v)),
                            total=error(v,q)))
    save_csv(ROOT/"components.csv",out)
    for h in H:
        for prefix in ("old_","delft_","storm_"):
            g=[r for r in out if r["h"]==h and r["model"]==prefix]
            print(h,prefix,np.median([[r[k] for k in ("along","cross","radial","total")] for r in g],0).round(2))


if __name__=="__main__":
    torch.set_num_threads(1)
    tr,val=map(development,("train","validation"))
    assert {r["id"] for r in tr}.isdisjoint(r["id"] for r in val)
    models={}
    for m in ARMS:
        params=fit(tr,m)
        candidates(val,m,params)
        models[m]=dict(params=params,choice=select(val,m))
    components(val)
    lock(ROOT/"models.json",models)
