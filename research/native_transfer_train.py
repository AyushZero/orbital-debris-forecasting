"""Matched development comparisons. Training-only event cross-fitting for distillation."""
from research.native_transfer import (OLD,ROOT,json,np,torch,network,features,initial,decode,
                                      coefficients,propagate,predict)
from research.native_train import groups,FOLDS,reference,propagate as analytical
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold
from collections import Counter
import csv


def dataset():
    rows=json.loads((OLD/"rows.json").read_text())
    tracks={}
    for folder in ("triad-v1","triad-low-v1","prop-v1","delft-v1","storm-v1","adaptive-v1","adaptive-v1/train"):
        for path in sorted((ROOT.parent/folder).glob("arcs-*.json")):
            for r in json.loads(path.read_text()):
                tracks.setdefault(r["tle"][-1][0],r["tle"])
    keys={}
    idx=[]
    for j,r in enumerate(rows):
        r["j"]=j
        idx.append(keys.setdefault(r["pair"][0],len(keys)))
    x,s=features([tracks[k] for k in keys])
    x,s=x[idx],s[idx]
    assert np.allclose(x[:,:27],np.load(OLD/"prefix.npz")["x"])
    return rows,x,s,s.new_tensor([r["d"] for r in rows])


def teacher(rows,x,s,d,q):
    _,p,v,_=analytical(s,d)
    axis=torch.linalg.cross(p,v)
    tangent=torch.linalg.cross(axis/axis.norm(dim=1,keepdim=True),p)
    phi=torch.atan2((q*tangent).sum(1),(q*p).sum(1))
    scale=(1+x[:,4].sinh().abs())*d.square()/p.norm(dim=1)
    X=np.column_stack((x,d))
    out=np.zeros(len(rows))
    for a,b in GroupKFold(3).split(X,groups=[r["group"] for r in rows]):
        tree=HistGradientBoostingRegressor(loss="absolute_error",random_state=17,max_iter=80,
                                          max_leaf_nodes=12,early_stopping=False)
        tree.fit(X[a],(phi/scale)[a].numpy())
        out[b]=tree.predict(X[b])
    angle=(scale*s.new_tensor(out))[:,None]
    return p*angle.cos()+tangent*angle.sin()


def train(rows,x,s,d,mode):
    x=x.clone()
    if mode=="fixed":
        x[:,29:]=0
    mu,sd=x.mean(0),x.std(0).clamp(min=.01)
    X=((x-mu)/sd).clamp(-4,4)
    q,v,ok=decode(initial([r["target"] for r in rows]))
    assert ok.all()
    guide=teacher(rows,x,s,d,q) if mode=="full" else None
    rates=coefficients(s)
    counts=Counter(r["id"] for r in rows)
    w=x.new_tensor([counts[r["id"]]**-.5 for r in rows])
    w/=w.mean()
    scale=5+x[:,27].sinh().abs()*d.square()
    nets=[]
    for seed in (17,29,41):
        torch.manual_seed(seed)
        net=network()
        opt=torch.optim.AdamW(net.parameters(),lr=.003)
        for step in range(40):
            opt.zero_grad()
            u=net(X)
            _,p,vel,_=propagate(s,d,x,u,mode,rates)
            dist=(p-q).norm(dim=1)
            loss=dist.log1p()+.08*dist/scale+.05*((vel-v).norm(dim=1)*850).log1p()
            if guide is not None:
                loss=loss+.25*((p-guide).norm(dim=1)/scale).log1p()
            ((w*loss).mean()+.01*u.square().mean()).backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),2.,error_if_nonfinite=True)
            opt.step()
        nets.append({k:v.tolist() for k,v in net.state_dict().items()})
    return dict(mode=mode,mu=mu.tolist(),sd=sd.tolist(),nets=nets)


def evaluate(x,s,d,fit):
    x=x.clone()
    if fit["mode"]=="fixed":
        x[:,29:]=0
    _,p,_,ok=predict(x,s,d,fit)
    return [a if b else None for a,b in zip(p.tolist(),ok.tolist())]


def run():
    torch.set_num_threads(1)
    ROOT.mkdir(exist_ok=True)
    rows,x,s,d=dataset()
    issued=[]
    for name in ["combined",*FOLDS]:
        tr,val,test=groups(rows,name)
        a=[r["j"] for r in tr]
        b=[r["j"] for r in val]
        q=decode(initial([r["target"] for r in val]))[0].numpy()
        fits={}
        for mode in ("fixed","bstar","adaptive","full"):
            fit=train(tr,x[a],s[a],d[a],mode)
            p=evaluate(x[b],s[b],d[b],fit)
            err=np.array([np.linalg.norm(v-t) if v is not None else 20000 for v,t in zip(p,q)])
            stats=[]
            for h in (1,3,7):
                e=err[[r["h"]==h for r in val]]
                stats.extend([np.median(e),e.mean(),np.percentile(e,90)])
            fits[mode]=(np.mean(np.log1p(stats)),fit)
            print(name,mode,np.round(stats,1),flush=True)
        best=min(fits,key=lambda k:fits[k][0])
        fit=fits[best][1]
        (ROOT/(name+".json")).write_text(json.dumps(fit,allow_nan=False))
        j=[r["j"] for r in test]
        for k,p in zip(j,evaluate(x[j],s[j],d[j],fit)):
            issued.append(dict(j=k,fold=name,mode=best,p=p))
        print("selected",best,flush=True)
    (ROOT/"issued.json").write_text(json.dumps(issued,allow_nan=False))
    score(rows,issued)


def score(rows,issued):
    def key(r):
        return r["id"],r["epoch"],int(r["h"])
    def read(path):
        with path.open() as f:
            return list(csv.DictReader(f))
    old={key(r):r for r in read(OLD/"scores.csv") if r["split"]=="test"}
    earlier={key(r):r for folder,file in (("unified-v1","scores"),("adaptive-v1","test"))
             for r in read(ROOT.parent/folder/(file+".csv"))}
    scores=[]
    for rec in issued:
        r=rows[rec["j"]]
        q,sgp=reference(r)
        row=old[key(r)].copy()
        assert abs(float(row["sgp4"])-sgp)<1e-5 and row["fold"]==rec["fold"]
        row.update(mode=rec["mode"],unified=earlier[key(r)]["unified"],
                   transfer=20000 if rec["p"] is None else np.linalg.norm(np.subtract(q,rec["p"])))
        scores.append(row)
    with (ROOT/"scores.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=scores[0])
        w.writeheader()
        w.writerows(scores)
    for name in ["combined","pooled",*FOLDS]:
        for h in "137":
            a=np.array([[float(r[k]) for k in ("sgp4","unified","neural","transfer")] for r in scores
                        if r["h"]==h and (r["fold"]==name or name=="pooled" and r["fold"]!="combined")])
            if len(a):
                print(name,h,len(a),np.round(np.median(a,0),2),np.round(a.mean(0),2),sum(a[:,3]<a[:,0]))


if __name__=="__main__":
    run()
