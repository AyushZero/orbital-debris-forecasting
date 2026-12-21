"""Ablation on development data: constrain drift to the epoch instead of extrapolating a quadratic fit."""
from research.prop_fit import (ROOT,read,lock,torch,np,nn,SEEDS,Specialist,records,targets,
                               prior,batch,digest,Path,correct,Satrec,error,Counter,lru_cache)
ARMS=("independent","numerical")


class Epoch(Specialist):
    def forward(self,x,b,d,p,u,e):
        s,v,c,rho,axis,speed,nd,energy,drift,curv,mad=b.unbind(1)
        dv,dm,beta,fast,slow,alt=self.layers(x).tanh().unbind(1)
        w=torch.cat((x[:,:2],x[:,24:29],x[:,61:67],x[:,71:75]),1)
        weather,tau=self.atmosphere(w).tanh().unbind(1)
        t=d[:,None]*self.u
        altitude=600+250*x[:,0]
        g=((350-altitude)/50).clamp(0,1)
        base=nd.clamp(min=.00001)
        # Recent mean-motion derivative is already local. Limit any additional
        # corrections instead of adding the full old-arc velocity offset.
        offset=.6*dm
        initial=dv*(1+.025*base.clamp(max=300))
        if self.arm=="numerical":
            initial=initial+v.clamp(-2,2)*(1-g)
        rho_change=.2*weather[:,None]*(-torch.expm1(-t/(2.5*tau.exp()[:,None])))
        drag=.14*beta[:,None]+.25*fast[:,None]*(-torch.expm1(-t/3))+.3*slow[:,None]*(-torch.expm1(-t/14))
        loss_rate=4*base*axis/(3*speed)
        # Regularized exponential atmosphere with learned scale height.
        feedback=(loss_rate[:,None]*t/(65+25*alt[:,None])).clamp(max=1.1)
        accel=2*base[:,None]*(feedback+rho_change+drag).exp()
        z=offset+initial*d+d.square()*(accel*(1-self.u)*self.w).sum(1)
        phi=(z/p.norm(dim=1))[:,None]
        return p*phi.cos()+u*phi.sin(),d*(accel*self.w).sum(1),accel[:,-1]


def train(rows,arm,seed):
    assert all(r["split"]=="train" for r in rows)
    torch.manual_seed(seed)
    net=Epoch(arm)
    args=batch(rows,arm)
    truth=torch.tensor([r["truth"] for r in rows],dtype=torch.double)
    target=torch.tensor([[r["drift"],r["acc"]] for r in rows],dtype=torch.double)
    counts=Counter(r["id"] for r in rows)
    w=torch.tensor([(2 if r["per"]<300 else 1)/counts[r["id"]]**.5 for r in rows],dtype=torch.double)
    w/=w.mean()
    rng=np.random.default_rng(seed)
    opt=torch.optim.AdamW(net.parameters(),lr=.0015)
    for epoch in range(24):
        if epoch==18:
            opt.param_groups[0]["lr"]=.00035
        for i in np.array_split(rng.permutation(len(rows)),6):
            opt.zero_grad()
            est,v,a=net(*(t[i] for t in args))
            err=(est-truth[i]).norm(dim=1)
            aux=(torch.stack((v,a),1).asinh()-target[i].asinh()).abs().sum(1)
            loss=torch.log1p(err.square())+.003*err/(1+args[2][i])+.25*aux
            (loss*w[i]).mean().backward()
            nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
    return net.eval()


@lru_cache(None)
def models(arm):
    result=[]
    for state in read(ROOT/("epoch-"+arm+".json")):
        model=Epoch(arm)
        model.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in state.items()})
        result.append(model.eval())
    return result


@torch.no_grad()
def estimate(rows,arm):
    args=batch(rows,arm)
    points=torch.stack([m(*args)[0] for m in models(arm)],1)
    cost=torch.cdist(points,points).sum(-1)
    p=points[torch.arange(len(points)),cost.argmin(-1)]
    if arm=="independent":
        return [correct(r,z,Satrec.twoline2rv(*r["pair"])) for r,z in zip(rows,p.tolist())]
    return p.tolist()


if __name__=="__main__":
    torch.set_num_threads(1)
    data=targets([r for r in records("train") if r["per"]<450])
    val=targets([r for r in records("validation") if r["per"]<300])
    scores=read(ROOT/"validation.json")
    for arm in ARMS:
        path=ROOT/("epoch-"+arm+".json")
        if not path.exists():
            group=[train(data,arm,s) for s in SEEDS]
            lock(path,[{k:v.tolist() for k,v in m.state_dict().items()} for m in group])
        for row,p in zip(val,estimate(val,arm)):
            row["err"]=error(p,row["truth"])
        for h in (1,3,7,30):
            e=[r["err"] for r in val if r["h"]==h]
            print(arm,h,np.median(e),np.mean(e),flush=True)
