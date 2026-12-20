"""One development sensitivity experiment with bounded angular acceleration."""
import json
from hashlib import sha256
from pathlib import Path

import numpy as np
import torch
from research.accuracy_fit import (ROOT, SEEDS, EPOCHS, PhaseODE, inputs, rotate,
                                   vectors, interval, atomic, save_csv)


class SignedPhase(PhaseODE):
    def forward(self,delta,x,steps=6):
        # Remove the initial half-blend forcing by subtracting its analytic
        # response. The network still sees the driven state during integration.
        cap = .01*x[:,0:1].square()
        bounded = cap*torch.tanh(delta/cap)
        return super().forward(bounded,x,steps)-bounded[:,0]/2


def fit(rows,physics,seed,path):
    torch.manual_seed(seed)
    net = SignedPhase()
    opt = torch.optim.AdamW(net.parameters(),lr=.01)
    p,t,d,x = inputs(rows,physics)
    target = vectors(rows,"truth")
    base = torch.log1p((p-target).square().sum(1))
    weights = torch.tensor([1/sum(a["id"]==r["id"] for a in rows) for r in rows],dtype=p.dtype)
    losses = []
    for i in range(EPOCHS):
        opt.zero_grad()
        diff = torch.log1p((rotate(p,t,net(d,x))-target).square().sum(1))-base
        loss = ((diff+diff.relu())*weights).sum()/weights.sum()
        if not loss.isfinite():
            raise ArithmeticError("Invalid loss")
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
        opt.step()
        losses.append(loss.item())
        if (i+1)%25==0:
            torch.save(dict(seed=seed,epoch=i+1,model=net.state_dict(),optimizer=opt.state_dict(),
                            physics=physics,loss=losses),path/f"{seed}-{i+1}.pt")
    return net.eval()


def main():
    torch.set_num_threads(1)
    source = ROOT/"matched.json"
    digest = lambda p: sha256(p.read_bytes()).hexdigest()
    config = json.loads((ROOT/"fit/config.json").read_text())
    assert digest(source)==config["data"]
    rows = json.loads(source.read_text())
    train = [r for r in rows if r["cloud"]=="fengyun"]
    dev = [r for r in rows if r["cloud"] in ("iridium","cosmos2251")]
    assert len(dev)==196 and len(train)==135
    out = ROOT/"guard"
    out.mkdir(exist_ok=False)
    atomic(out/"config.json",dict(**config,guard=digest(Path(__file__))))
    p,t,_,_ = inputs(dev,False)
    predictions = {"sgp4":p}
    for name,physics in (("neural",False),("hybrid",True)):
        folder = out/name
        folder.mkdir()
        models = [fit(train,physics,seed,folder) for seed in SEEDS]
        with torch.no_grad():
            _,_,d,x = inputs(dev,physics)
            angles = torch.stack([m(d,x) for m in models])
            predictions[name] = rotate(p,t,angles.mean(0))
            for seed,a in zip(SEEDS,angles):
                predictions[f"{name}-{seed}"] = rotate(p,t,a)
    atomic(out/"positions.json",{k:v.tolist() for k,v in predictions.items()})
    err = {k:(v-vectors(dev,"truth")).norm(dim=1).numpy() for k,v in predictions.items()}
    save_csv(out/"individual.csv",[dict(id=r["id"],cloud=r["cloud"],horizon=r["horizon"],
              **{k:a[i] for k,a in err.items()}) for i,r in enumerate(dev)])
    summary = []
    for h in ("7","30"):
        mask = np.array([r["horizon"]==h for r in dev])
        sub = [r for r in dev if r["horizon"]==h]
        b = err["sgp4"][mask]
        for name,values in err.items():
            a = values[mask]
            lo,hi = interval(a,b,sub)
            summary.append(dict(horizon=h,method=name,median=np.median(a),mean=a.mean(),
               p90=np.quantile(a,.9),wins=int(sum(a<b)),low=lo,high=hi,worst_delta=max(a-b)))
            print(h,name,np.round([np.median(a),a.mean(),np.quantile(a,.9),lo,hi],3))
    save_csv(out/"summary.csv",summary)
    atomic(out/"complete.json",{str(p.relative_to(out)):digest(p) for p in out.rglob("*") if p.is_file()})


if __name__=="__main__":
    main()
