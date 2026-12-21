"""Matched event folds and ablations. Freeze output before reference conversions."""
from collections import Counter
import csv
from research.raw_cv import collect,reference,FOLDS
from research.unified_train import partition,EXTRA
from research.unified_ode import target,predict
from research.coupled_ode import ROOT,Path,np,json,torch,network,control,dynamics,integrate,tensor

OLD=Path("results/unified-v1")


def train(x,s,y,rows):
    mean,sd=x.mean(0),x.std(0).clamp(min=.01)
    X=((x-mean)/sd).clamp(-4,4)
    count=Counter(r["id"] for r in rows)
    weight=tensor([count[r["id"]]**-.5 for r in rows])
    weight/=weight.mean()
    states=[]
    for seed in (17,29,41):
        torch.manual_seed(seed)
        net=network()
        opt=torch.optim.AdamW(net.parameters(),lr=.003)
        for step in range(32):
            opt.zero_grad()
            u=net(X)
            p=dynamics(s,u)
            dist=(p-y).norm(dim=1)
            scaled=dist/(5+s[:,6].abs()*s[:,7]*s[:,8]**2)
            loss=(weight*(dist.log1p()+.12*scaled.log1p())).mean()+.025*u.square().mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2,error_if_nonfinite=True)
            opt.step()
        states.append({k:v.tolist() for k,v in net.state_dict().items()})
    return dict(mean=mean.tolist(),sd=sd.tolist(),nets=states)


def evaluate(x,s,z,old,fit):
    u=control(x,fit)
    no_rn=u.clone()
    no_rn[:,5:]=0
    return dict(previous=predict(x[:,:24],s,old),refreshed=predict(x[:,:24],z,old),
                physics=integrate(z,torch.zeros(len(x),5)),tangent=dynamics(z,no_rn),coupled=dynamics(z,u))


def load():
    rows=collect()
    data=np.load(ROOT/"inputs.npz")
    for j,r in enumerate(rows):
        assert list(data["keys"][j])==[r["id"],r["epoch"],str(r["h"])]
        r["j"]=j
    return rows,*(tensor(data[k]) for k in ("x","s","z"))


def main():
    torch.set_num_threads(1)
    rows,x,s,z=load()
    y=integrate(tensor([target(r["target"]) for r in rows]),torch.zeros(len(rows),5))
    issued=[]
    for name in [*FOLDS,"combined"]:
        fit,val,test=partition(rows,name)
        idx=[r["j"] for r in fit]
        weights=train(x[idx],z[idx],y[idx],fit)
        (ROOT/f"{name}.json").write_text(json.dumps(weights,allow_nan=False))
        old=json.loads((OLD/f"{name}.json").read_text())
        if name=="combined":
            test=[r for r in rows if r["group"] in EXTRA]
        for split,g in (("test",test),("validation",val)):
            j=[r["j"] for r in g]
            points=evaluate(x[j],s[j],z[j],old,weights)
            issued.extend((name,split,k,{m:p[a].tolist() for m,p in points.items()}) for a,k in enumerate(j))
        print(name,len(idx),len(test),flush=True)
    (ROOT/"issued.json").write_text(json.dumps(issued,allow_nan=False))
    scores=[]
    for name,split,j,points in issued:
        r=rows[j]
        q,sgp=reference(r)
        scores.append(dict(fold=name,split=split,group=r["group"],id=r["id"],h=r["h"],epoch=r["epoch"],sgp4=sgp,
                           **{k:float(np.linalg.norm(np.subtract(v,q))) for k,v in points.items()}))
    with (ROOT/"scores.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=scores[0])
        w.writeheader()
        w.writerows(scores)


if __name__=="__main__":
    main()
