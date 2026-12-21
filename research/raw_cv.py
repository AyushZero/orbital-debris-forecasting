"""Retrospective event CV. No previous weights, positions or validation labels in training."""
import csv,json,hashlib
from collections import Counter
from pathlib import Path
from research.raw_orbit import encode,model,position,torch,np

ROOT=Path("results/raw-v1")
EVENTS={"1982-092":"Cosmos1408","2006-026":"Cosmos2421","2006-057":"USA193",
        "1993-036":"Collision","1997-051":"Collision","2009-042":"Breeze2009"}
FOLDS=sorted(set(EVENTS.values()))
VARIANTS=("single","windows","balanced","augmented")
SEEDS=(17,29,41,53,67)


def collect():
    with open("data/raw/space-track/satcat.csv",encoding="utf-8-sig") as f:
        cat={r["NORAD_CAT_ID"]:r["INTLDES"][:8] for r in csv.DictReader(f)}
    rows={}
    for folder in ("triad-v1","triad-low-v1","prop-v1","delft-v1","storm-v1"):
        for file in sorted(Path("results",folder).glob("arcs-*.json")):
            labels=json.loads(file.with_name(file.name.replace("arcs","labels")).read_text())
            for r in json.loads(file.read_text()):
                if not 155<=r["per"]<300:
                    continue
                g=cat[r["id"]]
                for h,t in r["targets"].items():
                    if int(h)>7:
                        continue
                    pairs=r["tle"]
                    k=(r["id"],pairs[-1][0][18:32],int(h))
                    d=t-r["day"]
                    target=labels[r["uid"]][h]
                    assert target[0][2:7]==k[0] and abs(float(target[0][20:32])-t)<1e-6
                    if k in rows:
                        assert rows[k]["target"]==target
                        continue
                    x,state=encode(pairs,d)
                    thin=pairs[::2]+([pairs[-1]] if len(pairs)%2==0 else [])
                    alt=encode(thin,d)[0] if len(thin)>=3 else x
                    rows[k]=dict(id=k[0],epoch=k[1],h=k[2],group=EVENTS.get(g,g),x=x,alt=alt,
                                 state=state,target=target,pair=pairs[-1],d=d)
    return sorted(rows.values(),key=lambda r:r["epoch"])


def split(rows,event):
    def validation(g):
        return g not in FOLDS and int(hashlib.sha256(g.encode()).hexdigest(),16)%5==0
    sets=([r for r in rows if r["group"]!=event and not validation(r["group"])],
          [r for r in rows if validation(r["group"])],[r for r in rows if r["group"]==event])
    for key in ("group","id"):
        groups=[set(r[key] for r in s) for s in sets]
        assert sum(map(len,groups))==len(set.union(*groups))
    return sets


def reference(r):
    # Scoring only. Compare two TEME predictions to the same later catalogue state.
    from sgp4.api import Satrec
    s=Satrec.twoline2rv(*r["pair"])
    q=Satrec.twoline2rv(*r["target"])
    code,p,_=s.sgp4(q.jdsatepoch,q.jdsatepochF)
    fail,y,_=q.sgp4(q.jdsatepoch,q.jdsatepochF)
    assert not fail
    return y,20000. if code else float(np.linalg.norm(np.subtract(p,y)))


def tensor(a):
    return torch.tensor(a,dtype=torch.double)


def train(rows,variant):
    from research.raw_orbit import elements,MU
    if variant=="single":
        first={}
        for r in rows:
            first.setdefault((r["id"],r["h"]),r)
        rows=list(first.values())
    x=tensor([r["x"] for r in rows])
    mu,sd=x.mean(0),x.std(0).clamp(min=.01)
    alt=tensor([r["alt"] for r in rows])
    X=[((z-mu)/sd).clamp(-4,4) for z in (x,alt)]
    state=tensor([r["state"] for r in rows])
    # Raw mean elements at the target epoch, no catalogue propagation or pretrained teacher.
    target=[]
    for r in rows:
        _,i,node,e,arg,M,n,c,_=elements(r["target"])
        target.append([i,node,e,arg,M,n,c,(MU/(n/86400)**2)**(1/3),0])
    y=position(tensor(target),torch.zeros(len(rows),3))
    counts=Counter(r["group"] for r in rows)
    weight=tensor([counts[r["group"]]**(-.5) if variant in ("balanced","augmented") else 1 for r in rows])
    weight/=weight.mean()
    nets=[]
    for seed in SEEDS:
        torch.manual_seed(seed)
        net=model()
        opt=torch.optim.AdamW(net.parameters(),lr=.006)
        for i in range(45):
            obs=X[0]
            if variant=="augmented":
                obs=torch.where(torch.rand(len(rows),1)<.3,X[1],obs)
            dist=(position(state,net(obs))-y).norm(dim=1)
            loss=(dist.log1p()*weight).mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
        nets.append(net)
    return mu,sd,nets


@torch.no_grad()
def evaluate(rows,models):
    x=tensor([r["x"] for r in rows])
    state=tensor([r["state"] for r in rows])
    zero=torch.zeros(len(rows),3)
    points={"fixed":position(state,zero,False),"shape":position(state,zero)}
    for name,(mu,sd,nets) in models.items():
        X=((x-mu)/sd).clamp(-4,4)
        points[name]=position(state,torch.stack([m(X) for m in nets]).median(0).values)
    scored=[]
    for i,r in enumerate(rows):
        y,sgp=reference(r)
        scored.append(dict(id=r["id"],epoch=r["epoch"],group=r["group"],h=r["h"],sgp4=sgp,
                           **{k:float(np.linalg.norm(v[i].numpy()-y)) for k,v in points.items()}))
    return scored


def main():
    torch.set_num_threads(1)
    ROOT.mkdir(exist_ok=True)
    rows=collect()
    print(len(rows),flush=True)
    for event in FOLDS:
        trainset,val,test=split(rows,event)
        print(event,len(trainset),len(val),len(test),flush=True)
        models={v:train(trainset,v) for v in VARIANTS}
        scores=evaluate(val,models)
        choice=min(VARIANTS,key=lambda v:np.mean([np.log1p(r[v]) for r in scores]))
        mu,sd,nets=models[choice]
        (ROOT/(event+".json")).write_text(json.dumps(dict(variant=choice,mu=mu.tolist(),sd=sd.tolist(),
            nets=[{k:t.tolist() for k,t in net.state_dict().items()} for net in nets])))
        for name,batch in (("validation",scores),("test",evaluate(test,models))):
            for r in batch:
                r.update(selected=r[choice],variant=choice)
            with (ROOT/f"{event}-{name}.csv").open("w",newline="") as f:
                w=csv.DictWriter(f,fieldnames=batch[0])
                w.writeheader()
                w.writerows(batch)
        print(choice,flush=True)


if __name__=="__main__":
    main()
