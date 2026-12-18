"""Post hoc checks of training isolation, gradient flow and influential cases."""
from pathlib import Path
import numpy as np
import torch
from research.s12_train import FIT, EPOCHS, restore
from research.s12_model import ROOT, DATA, o, dataset, tensors, loss_one

OUT = ROOT/"audit"


def main():
    torch.set_num_threads(1)
    OUT.mkdir(exist_ok=True)
    paths = [p/(s+".json") for p in (DATA, FIT, ROOT/"report",ROOT/"score") for s in ("inputs","complete")]
    for p in paths:
        o.g.verify(p)
    path = FIT/"joint-12"/f"epoch-{EPOCHS}.pt"
    o.receipt(OUT/"inputs.json",[*paths,path,Path(__file__)])
    data,x,norm = dataset()
    train = [i for i,r in enumerate(data) if r["split"]=="train"]
    net,_,_ = restore(path,"joint",12)
    masked = [r if i in train else dict(series=[[0.]*7],context=[0.]*13) for i,r in enumerate(data)]
    alt,norm2 = tensors(masked,train)
    assert norm==norm2
    with torch.no_grad():
        diff = float((net(*x)[train]-net(*alt)[train]).abs().max())
        assert diff<1e-12
    for r in data:
        t = np.array(r["series"])[:,0]
        assert t[-1]==0 and np.all(np.diff(t)>0)
        assert all(y[0]>r["origin"][0] for y in r["targets"].values())
    i = next(i for i in train if {"1","3"}<=data[i]["targets"].keys()
             and .05<data[i]["base"][2]<.15)
    def objective():
        return loss_one(data[i],net(*(a[i:i+1] for a in x))[0],"joint")[0]
    objective().backward()
    param = net.head[2].bias
    grad = param.grad.numpy().copy()
    numeric = []
    with torch.no_grad():
        for j in range(3):
            orig = param[j].item()
            h = .0001
            param[j] = orig+h
            plus = objective().item()
            param[j] = orig-h
            minus = objective().item()
            param[j] = orig
            numeric.append((plus-minus)/(2*h))
    error = np.linalg.norm(grad-numeric)/np.linalg.norm(grad)
    checks = dict(id=data[i]["id"],analytic=grad.tolist(),numeric=numeric,relative=error,
                  masked_max=diff,train=len(train))
    print(checks)
    o.atomic(OUT/"gradient.json",checks)
    rows = []
    changes = o.load(ROOT/"report/changes.csv")
    for h in ("1","3","7"):
        sub = [r for r in changes if r["split"]=="valid" and r["horizon"]==h]
        best = min(sub,key=lambda r:float(r["delta"]))
        groups = {"all":sub,"without_best":[r for r in sub if r!=best]}
        for cloud in sorted({r["cloud"] for r in sub}):
            groups[cloud] = [r for r in sub if r["cloud"]==cloud]
        for label,grp in groups.items():
            a,b = np.array([[float(r[k]) for k in ("coupled","joint")] for r in grp]).T
            rows.append(dict(horizon=h,group=label,n=len(grp),best_id=best["id"],
                             coupled=np.median(a),joint=np.median(b),mean_change=np.mean(b-a),
                             wins=sum(b<a),losses=sum(b>a)))
    o.save_csv(OUT/"sensitivity.csv",rows)
    o.receipt(OUT/"complete.json",[OUT/"inputs.json",OUT/"gradient.json",OUT/"sensitivity.csv"])


if __name__=="__main__":
    main()
