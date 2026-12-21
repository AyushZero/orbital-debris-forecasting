"""Fit on historical targets, then compare on held-out groups and laser observations."""
import csv,time
from collections import Counter
from research.native_ode import ROOT,json,np,torch,network,coefficients,decode,propagate,controls
from research.native_elements import initial,R
from research.raw_cv import FOLDS,reference
from research.unified_train import partition,EXTRA


def train(x,s,d,y,seeds=(17,29,41),epochs=32):
    mu,sd=x.mean(0),x.std(0).clamp(min=.01)
    x=((x-mu)/sd).clamp(-4,4)
    q,v,ok=decode(y)
    assert ok.all()
    rates=coefficients(s)
    n0=s[:,5]
    base=propagate(s,d,rates=rates)
    raw=(base[1]-q).norm(dim=1)
    # Joint element, velocity and position loss. Avoid singular angular labels at e=0.
    def vec(z):
        i,O,e,w,M,n,a,b=z.T
        return torch.stack([i,O.sin()*i.sin(),O.cos()*i.sin(),e*w.sin(),e*w.cos(),(n-n0)/n0],1)
    labels=vec(y)
    scale=1.e-5+(vec(base[0])-labels).abs()
    nets=[]
    for seed in seeds:
        torch.manual_seed(seed)
        net=network()
        opt=torch.optim.AdamW(net.parameters(),lr=.0025)
        for step in range(epochs):
            opt.zero_grad()
            u=net(x)
            z,p,w,_=propagate(s,d,u,rates)
            dist=(p-q).norm(dim=1)
            vel=(w-v).norm(dim=1)*850
            aux=((vec(z)-labels)/scale).abs().log1p().mean(1)
            loss=dist.log1p()+.12*vel.log1p()+.12*aux
            loss=loss+.3*torch.relu(dist.log1p()-raw.log1p())+.02*u.square().mean(1)
            loss.mean().backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
        nets.append({k:t.tolist() for k,t in net.state_dict().items()})
    return dict(mu=mu.tolist(),sd=sd.tolist(),nets=nets)


def groups(rows,name):
    tr,val,test=partition([r for r in rows if r['source']=='original'],name)
    tr.extend(r for r in rows if r["source"]=="added")
    if name=="combined":
        test=[r for r in rows if r["source"]=="fresh" or r["group"] in EXTRA]
    for key in ("group","id"):
        sets=[{r[key] for r in g} for g in (tr,val,test)]
        assert sum(map(len,sets))==len(set.union(*sets))
    return tr,val,test


def main():
    torch.set_num_threads(1)
    rows=json.loads((ROOT/"rows.json").read_text())
    data=np.load(ROOT/"prefix.npz")
    x,s=[torch.from_numpy(data[k]) for k in ("x","s")]
    for i,r in enumerate(rows):
        r["j"]=i
    d=s.new_tensor([r["d"] for r in rows])
    out=[]
    for name in ["combined",*FOLDS]:
        start=time.perf_counter()
        tr,val,test=groups(rows,name)
        j=[r["j"] for r in tr]
        path=ROOT/(name+".json")
        if not path.exists():
            fit=train(x[j],s[j],d[j],initial([r["target"] for r in tr]))
            path.write_text(json.dumps(fit,allow_nan=False))
        fit=json.loads(path.read_text())
        for split,g in (("validation",val),("test",test)):
            j=[r["j"] for r in g]
            u=controls(x[j],fit)
            for method,h in (("analytical",None),("neural",u)):
                z,p,v,ok=propagate(s[j],d[j],h)
                if h is None:
                    batch=[dict(j=k,fold=name,split=split) for k in j]
                for r,a,b,good in zip(batch,p.tolist(),v.tolist(),ok.tolist()):
                    r[method]=[a,b] if good else None
            out.extend(batch)
        print(name,len(tr),len(test),round(time.perf_counter()-start,1),flush=True)
    (ROOT/"issued.json").write_text(json.dumps(out,allow_nan=False))
    scores=[]
    for rec in out:
        r=rows[rec["j"]]
        q,sgp=reference(r)
        score={k:r[k] for k in ("id","epoch","group","source","h")}
        score.update(fold=rec["fold"],split=rec["split"],sgp4=sgp)
        for m in ("analytical","neural"):
            score[m]=20000 if rec[m] is None else np.linalg.norm(np.subtract(q,rec[m][0]))
        scores.append(score)
    with (ROOT/"scores.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=scores[0])
        w.writeheader()
        w.writerows(scores)
    print("largest control discrepancy",max(abs(r["analytical"]-r["sgp4"]) for r in scores))


if __name__=="__main__":
    main()
