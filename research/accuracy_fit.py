"""Development-only reduced neural ODE for along-track acceleration.

For each requested horizon, the forcing uses forecast disagreement at that
horizon. The normalized-time IVP corrects position, not Cartesian velocity.
"""
import json
from hashlib import sha256
import numpy as np
import torch
from torch import nn
from research.accuracy_data import ROOT
from research.catalogue_reference import save_csv
from debris.prepare import atomic

SEEDS = (31,32,33)
EPOCHS = 100


def vectors(rows, prefix, axes="xyz"):
    return torch.tensor([[float(r[prefix+"_"+a]) for a in axes] for r in rows],
                        dtype=torch.double)


def inputs(rows, physics):
    pos = vectors(rows,"base")
    normal = torch.linalg.cross(pos, vectors(rows,"base","uvw"))
    tangent = torch.linalg.cross(nn.functional.normalize(normal), pos)
    smooth = vectors(rows,"smooth")
    numerical = torch.tensor([r["ode"] if physics and r["ode"] is not None
                              else p.tolist() for r,p in zip(rows,pos)],dtype=pos.dtype)
    def offset(p):
        return torch.atan2((p*tangent).sum(1),(p*pos).sum(1)).clamp(-.1,.1)
    delta = torch.stack((offset(smooth),offset(numerical)),1)
    def field(key):
        return torch.tensor([float(r[key]) for r in rows],dtype=pos.dtype)
    # Dimensionless fixed scales, no target statistics.
    mad = field("mad_b")+1e-6
    x = torch.stack((field("actual_days")/30, (field("altitude")-700)/400,
                     field("ecc")*10, torch.asinh(field("median_b")*1e4)/4,
                     torch.asinh((field("bstar")-field("median_b"))/mad)/2,
                     torch.asinh(field("drift_b")/mad)/2, field("span")/14,
                     torch.asinh(delta[:,0]*100)/3, torch.asinh(delta[:,1]*100)/3),1)
    assert torch.isfinite(x).all()
    return pos,tangent,delta,x.clamp(-4,4)


class PhaseODE(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(12,8),nn.Tanh(),nn.Linear(8,2)).double()
        nn.init.zeros_(self.net[-1].weight)
        nn.init.zeros_(self.net[-1].bias)

    def forward(self,delta,x,steps=6):
        # q'' = 2 sum(w_i * delta_i). Zero initial phase and rate corrections.
        def rhs(t,y):
            q,v = y.unbind(1)
            state = torch.stack((torch.full_like(q,t), q*10, v*5),1)
            raw = self.net(torch.cat((x,state),1))
            w = torch.stack((raw[:,0].sigmoid(), .25*raw[:,1].tanh()),1)
            return torch.stack((v,2*(w*delta).sum(1)),1)
        y = torch.zeros_like(delta)
        h = 1/steps
        for i in range(steps):
            t = i*h
            a = rhs(t,y)
            b = rhs(t+h/2,y+h*a/2)
            c = rhs(t+h/2,y+h*b/2)
            d = rhs(t+h,y+h*c)
            y = y+h*(a+2*b+2*c+d)/6
        return y[:,0]


def rotate(pos,tangent,angle):
    return pos*angle.cos()[:,None]+tangent*angle.sin()[:,None]


def train(rows,physics,seed,folder):
    torch.manual_seed(seed)
    net = PhaseODE()
    opt = torch.optim.AdamW(net.parameters(),lr=.01)
    p,t,d,x = inputs(rows,physics)
    truth = vectors(rows,"truth")
    counts = {k:sum(r["id"]==k for r in rows) for k in {r["id"] for r in rows}}
    weights = torch.tensor([1/counts[r["id"]] for r in rows],dtype=p.dtype)
    history = []
    for epoch in range(EPOCHS):
        opt.zero_grad()
        err = rotate(p,t,net(d,x))-truth
        loss = (torch.log1p(err.square().sum(1))*weights).sum()/weights.sum()
        if not loss.isfinite():
            raise ArithmeticError("Non-finite training objective")
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
        opt.step()
        history.append(loss.item())
        if (epoch+1)%25 == 0:
            torch.save(dict(epoch=epoch+1,model=net.state_dict(),optimizer=opt.state_dict(),
                            loss=history,seed=seed,physics=physics),
                       folder/f"{seed}-{epoch+1}.pt")
    return net.eval()


def interval(pred,ref,rows):
    rng = np.random.default_rng(3133)
    groups = [[i for i,r in enumerate(rows) if r["cloud"]==c]
              for c in sorted({r["cloud"] for r in rows})]
    idx = np.hstack([rng.choice(g,(10000,len(g))) for g in groups])
    return np.quantile(np.median(pred[idx],1)-np.median(ref[idx],1),[.025,.975]).tolist()


def main():
    torch.set_num_threads(1)
    source = ROOT/"matched.json"
    rows = json.loads(source.read_text())
    train_rows = [r for r in rows if r["cloud"]=="fengyun"]
    dev = [r for r in rows if r["cloud"] in ("cosmos2251","iridium")]
    assert len(dev)==196 and len(rows)==len(train_rows)+len(dev)
    assert max(float(r["epoch"]) for r in train_rows)<min(float(r["origin"]) for r in dev)
    out = ROOT/"fit"
    out.mkdir(exist_ok=False)
    digest = lambda p:sha256(p.read_bytes()).hexdigest()
    atomic(out/"config.json",dict(data=digest(source),code=digest(ROOT.parents[1]/"research/accuracy_fit.py"),
                                  seeds=SEEDS,epochs=EPOCHS,train=len(train_rows),
                                  ids=sorted({r["id"] for r in train_rows})))
    p,t,d,_ = inputs(dev,False)
    predictions = dict(sgp4=p, smooth=vectors(dev,"smooth"), half=rotate(p,t,d[:,0]/2))
    for name,physics in (("neural",False),("hybrid",True)):
        folder = out/name
        folder.mkdir()
        models = [train(train_rows,physics,s,folder) for s in SEEDS]
        with torch.no_grad():
            _,_,delta,x = inputs(dev,physics)
            angles = torch.stack([net(delta,x) for net in models])
            fine = torch.stack([net(delta,x,12) for net in models])
            print(name,"max step-halving effect km",((angles-fine).abs()*p.norm(dim=1)).max().item())
            predictions[name] = rotate(p,t,angles.mean(0))
            for seed,a in zip(SEEDS,angles):
                predictions[f"{name}-{seed}"] = rotate(p,t,a)
    atomic(out/"positions.json", {k:v.tolist() for k,v in predictions.items()})
    errors = {k:(v-vectors(dev,"truth")).norm(dim=1).numpy() for k,v in predictions.items()}
    np.testing.assert_allclose(errors["sgp4"],[float(r["error_km"]) for r in dev],atol=1e-6)
    for m in ("coupled","s13"):
        errors[m] = np.array([r[m] for r in dev])
    save_csv(out/"individual.csv",[dict(id=r["id"],cloud=r["cloud"],horizon=r["horizon"],
             **{m:v[i] for m,v in errors.items()}) for i,r in enumerate(dev)])
    summary = []
    for h in ("7","30"):
        mask = np.array([r["horizon"]==h for r in dev])
        sub = [r for r in dev if r["horizon"]==h]
        for name,arr in errors.items():
            a = arr[mask]
            row = dict(horizon=h,method=name,n=len(a),median=np.median(a),mean=a.mean(),
                       p90=np.quantile(a,.9),extreme=int(sum(a>10000)))
            if name=="hybrid":
                for ref in ("sgp4","smooth","half","neural"):
                    b = errors[ref][mask]
                    row[ref+"_low"],row[ref+"_high"] = interval(a,b,sub)
                    row[ref+"_wins"] = int(sum(a<b))
            print(h,name,*np.round([row["median"],row["mean"],row["p90"]],2))
            summary.append(row)
    save_csv(out/"summary.csv",summary)
    atomic(out/"complete.json",{str(p.relative_to(out)):digest(p) for p in out.rglob("*") if p.is_file()})


if __name__=="__main__":
    main()
