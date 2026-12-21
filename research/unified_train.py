"""Event-disjoint development with independently trained weights per fold."""
import csv,json
from collections import Counter
from research.raw_cv import collect,split,FOLDS,reference
from research.unified_ode import np,torch,network,integrate,tensor,target,predict,inputs
from research.unified_env import ROOT

EXTRA=("2012-044","2022-151")


def train(x,s,y,rows,seeds,epochs):
    mu,sd=x.mean(0),x.std(0).clamp(min=.01)
    X=((x-mu)/sd).clamp(-4,4)
    counts=Counter(r["id"] for r in rows)
    w=tensor([counts[r["id"]]**-.5 for r in rows])
    w/=w.mean()
    nets=[]
    for seed in seeds:
        torch.manual_seed(seed)
        net=network(X.shape[1])
        opt=torch.optim.AdamW(net.parameters(),lr=.003)
        for step in range(epochs):
            opt.zero_grad()
            control=net(X)
            dist=(integrate(s,control)-y).norm(dim=1)
            loss=(w*(dist.log1p()+.08*dist/(5+s[:,6].abs()*s[:,7]*s[:,8]**2))).mean()+.01*control.square().mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.,error_if_nonfinite=True)
            opt.step()
        nets.append({k:v.tolist() for k,v in net.state_dict().items()})
    return dict(mu=mu.tolist(),sd=sd.tolist(),nets=nets)


def partition(rows,event):
    # Keep the two extra populations entirely outside all fits.
    base=[r for r in rows if r["group"] not in EXTRA]
    fit,val,_=split(base,event)
    test=[r for r in rows if r["group"]==event]
    assert set(r["id"] for r in fit+val).isdisjoint(r["id"] for r in test)
    return fit,val,test


def main():
    torch.set_num_threads(1)
    ROOT.mkdir(exist_ok=True)
    rows=collect()
    x,s=map(tensor,inputs(rows))
    y=integrate(tensor([target(r["target"]) for r in rows]),torch.zeros(len(rows),5))
    for j,r in enumerate(rows):
        r["j"]=j
    tests=[]
    for event in [*FOLDS,"combined"]:
        fit,val,test=partition(rows,event)
        j=[r["j"] for r in fit]
        print(event,len(j),len(val),len(test),flush=True)
        weights=train(x[j],s[j],y[j],fit,(17,29,41),32)
        (ROOT/f"{event}.json").write_text(json.dumps(weights))
        if event=="combined":
            test=[r for r in rows if r["group"] in EXTRA]
        tests.extend(test)
    issued=[]
    for event in (*FOLDS,*EXTRA):
        test=[r for r in tests if r["group"]==event]
        idx=[r["j"] for r in test]
        name="combined" if event in EXTRA else event
        weights=json.loads((ROOT/f"{name}.json").read_text())
        p=predict(x[idx],s[idx],weights)
        base=integrate(s[idx],torch.zeros(len(idx),5))
        for r,a,b in zip(test,p.tolist(),base.tolist()):
            issued.append((r["j"],a,b))
    (ROOT/"issued.json").write_text(json.dumps(issued,allow_nan=False))
    scores=[]
    for j,a,b in issued:
        r=rows[j]
        truth,sgp=reference(r)
        scores.append(dict(group=r["group"],id=r["id"],epoch=r["epoch"],h=r["h"],sgp4=sgp,
                           physics=np.linalg.norm(np.subtract(b,truth)),unified=np.linalg.norm(np.subtract(a,truth))))
    with (ROOT/"scores.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=scores[0])
        w.writeheader()
        w.writerows(scores)


if __name__=="__main__":
    main()
