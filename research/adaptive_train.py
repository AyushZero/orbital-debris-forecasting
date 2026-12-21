"""Fit only on established training launches. Issue the fresh forecasts before reading labels."""
from collections import Counter
import csv
from research.adaptive_inventory import ROOT,YEARS,read,lock,members
from research.adaptive_ode import torch,Adaptive,tensor,features,controls,dynamics,encode,prepare,np
from research.coupled_train import load,partition,target,integrate,predict,OLD,control,ROOT as PREV,reference
from research.full_train import digest
from pathlib import Path


def new_data(folder,train=False):
    rows,prefixes=[],[]
    for year in YEARS:
        labels=read(folder/f"labels-{year}.json") if train else None
        for arc in read(folder/f"arcs-{year}.json"):
            assert arc["split"]==("train" if train else "test")
            for h,t in arc["targets"].items():
                if int(h)>7:
                    continue
                pairs=arc["tle"]
                d=t-arc["day"]
                x,s=encode(pairs,d)
                row=dict(uid=arc["uid"],year=year,id=arc["id"],group=arc["event"],pair=pairs[-1],
                         epoch=pairs[-1][0][18:32],h=int(h),d=d,state=s,x=x)
                if train:
                    row["target"]=labels[arc["uid"]][h]
                rows.append(row)
                prefixes.append(pairs)
    return rows,*prepare(rows,prefixes)


def training():
    rows,x,s,z=load()
    fit,val,_=partition(rows,"combined")
    extra,xx,ss,zz=new_data(ROOT/"train",True)
    assert {r["group"] for r in extra}<={r["group"] for r in fit}
    assert {r["id"] for r in extra}.isdisjoint(r["id"] for r in val)
    for i,r in enumerate(extra):
        r["j"]=len(rows)+i
    return fit+extra,val,torch.cat((x,xx)),torch.cat((s,ss)),torch.cat((z,zz))


def learn(rows,x,z):
    y=integrate(tensor([target(r["target"]) for r in rows]),torch.zeros(len(rows),5))
    inputs=features(x,z)
    mu,sd=inputs.mean(0),inputs.std(0).clamp(min=.01)
    X=((inputs-mu)/sd).clamp(-4,4)
    count=Counter(r["id"] for r in rows)
    weight=tensor([count[r["id"]]**-.5 for r in rows])
    weight/=weight.mean()
    states=[]
    for seed in (17,29,41):
        torch.manual_seed(seed)
        net=Adaptive()
        opt=torch.optim.AdamW(net.parameters(),lr=.004)
        for step in range(48):
            opt.zero_grad()
            u=net(X)
            dist=(dynamics(z,u)-y).norm(dim=1)
            scaled=dist/(5+z[:,6].abs()*z[:,7]*z[:,8]**2)
            loss=(weight*(dist.log1p()+.12*scaled.log1p())).mean()+.025*u.square().mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2,error_if_nonfinite=True)
            opt.step()
        states.append({k:v.tolist() for k,v in net.state_dict().items()})
    return dict(mu=mu.tolist(),sd=sd.tolist(),nets=states)


def estimate(x,s,z,fit):
    return dict(unified=predict(x[:,:24],s,read(OLD/"combined.json")),
                coupled=dynamics(z,control(x,read(PREV/"combined.json"))),
                physics=dynamics(z,torch.zeros(len(x),7)),adaptive=dynamics(z,controls(x,z,fit)))


def score(rows,points,name):
    out=[]
    labels={}
    for i,r in enumerate(rows):
        if name=="test":
            y=r["year"]
            if y not in labels:
                labels[y]=read(ROOT/f"labels-{y}.json")
            r["target"]=labels[y][r["uid"]][str(r["h"])]
            assert r["id"]==r["target"][0][2:7] and abs(float(r["target"][0][20:32])-float(r["epoch"][2:])-r["d"])<1e-6
        truth,sgp=reference(r)
        out.append(dict(id=r["id"],epoch=r["epoch"],group=r["group"],h=r["h"],sgp4=sgp,
                        **{k:np.linalg.norm(np.subtract(v[i],truth)) for k,v in points.items()}))
    with (ROOT/(name+".csv")).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=out[0])
        w.writeheader()
        w.writerows(out)
    for h in (1,3,7):
        g=[r for r in out if r["h"]==h]
        e=np.array([[r[m] for m in ("sgp4",*points)] for r in g])
        print(name,h,len(g),np.median(e,0).round(3),np.percentile(e,90,axis=0).round(2),sum(e[:,-1]<e[:,0]))


def main():
    torch.set_num_threads(1)
    tr,val,x,s,z=training()
    print("training validation",len(tr),len(val),flush=True)
    idx=[r["j"] for r in tr]
    fit=learn(tr,x[idx],z[idx])
    lock(ROOT/"model.json",fit)
    idx=[r["j"] for r in val]
    score(val,{k:v.tolist() for k,v in estimate(x[idx],s[idx],z[idx],fit).items()},"validation")
    test,x,s,z=new_data(ROOT)
    allowed=members()
    assert all(allowed[r["id"].encode()]==(r["group"],"test") for r in test)
    for key in ("group","id"):
        assert {r[key] for r in test}.isdisjoint(r[key] for r in tr+val)
    files=[ROOT/"model.json",OLD/"combined.json",PREV/"combined.json",Path(__file__),Path("research/adaptive_ode.py"),
           *sorted(ROOT.glob("arcs-*.json"))]
    lock(ROOT/"freeze.json",dict(primary="adaptive",files={str(p):digest(p) for p in files}))
    pts={k:v.tolist() for k,v in estimate(x,s,z,fit).items()}
    assert all(np.isfinite(v).all() for v in pts.values())
    lock(ROOT/"issued.json",dict(keys=[[r["uid"],r["h"]] for r in test],points=pts))
    score(test,pts,"test")


if __name__=="__main__":
    main()
