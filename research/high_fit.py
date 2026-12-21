"""High-altitude specialist using velocity histories and a bounded drag law."""
from research.cartesian_fit import ROOT,OLD,read,lock,np,torch,nn,pack,distance,positions,load_model,nets,Continuous
from research.phase_study import save_csv


class High(Continuous):
    def __init__(self):
        super().__init__()
        self.head=nn.Sequential(nn.Linear(61,40),nn.Tanh(),nn.Linear(40,20),nn.Tanh(),nn.Linear(20,5))
        nn.init.zeros_(self.head[-1].weight)
        nn.init.zeros_(self.head[-1].bias)
        self.double()


def train(data,seed):
    torch.manual_seed(seed)
    net=High()
    x,d,b,p,u,y=pack(data)
    opt=torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.04)
    rng=np.random.default_rng(seed)
    for epoch in range(48):
        for i in np.array_split(rng.permutation(len(data)),8):
            opt.zero_grad()
            err=distance(net(x[i],d[i],b[i]),p[i],u[i],y[i])
            loss=(torch.where(d[i]<10,2.,1.)*torch.log1p(err**2)).mean()
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
    return net.eval()


def load():
    result=[]
    for weights in read(ROOT/"high-weights.json"):
        net=High()
        net.load_state_dict({k:torch.tensor(v,dtype=torch.double) for k,v in weights.items()})
        result.append(net.eval())
    return result


def estimate(rows):
    return dict(energy=positions(rows,load()),
        phase=positions([dict(r,x=r["x"][:41]) for r in rows],nets()),
        previous=positions([dict(r,x=r["x"][:29]) for r in rows],load_model()))


if __name__=="__main__":
    torch.set_num_threads(1)
    sets={name:read(ROOT/("energy-"+name+".json")) for name in ("original","val","later","modern")}
    data=[r for part in sets.values() for r in part if r["split"]=="train"]
    ids={r["id"] for r in data}
    assert not ids.intersection(r["id"] for r in read(ROOT/"high-inputs.json"))
    print("train",len(data),flush=True)
    trained=[train(data,s) for s in (51,52,53)]
    lock(ROOT/"high-weights.json",[{k:v.tolist() for k,v in net.state_dict().items()} for net in trained])
    for name in ("val","later","modern"):
        val=[r for r in sets[name] if r["split"]=="validation" and r["x"][0]>.4]
        assert not ids.intersection(r["id"] for r in val)
        q=np.array([r["truth"] for r in val])
        h=np.array([r["h"] for r in val])
        for arm,p in estimate(val).items():
            e=np.linalg.norm(p-q,axis=1)
            print(name,arm,[round(float(np.median(e[h==k])),3) for k in (7,30)],flush=True)
