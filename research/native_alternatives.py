"""Published ESA demonstration weights and train-only tree regression baseline."""
from research.prop_dsgp import dsgp4,published,precision
from research.native_train import groups,ROOT,json,np,torch,csv,initial,decode,propagate
from sklearn.ensemble import HistGradientBoostingRegressor


@precision()
def esa(rows):
    model=published()
    epochs=torch.tensor([r["d"]*1440 for r in rows])
    output=model([dsgp4.TLE(r["pair"]) for r in rows],epochs)
    return output[:,:3].detach().numpy()*model.normalization_R


def main():
    torch.set_num_threads(1)
    data=json.loads((ROOT/"rows.json").read_text())
    for j,r in enumerate(data):r["j"]=j
    prefix=np.load(ROOT/"prefix.npz")
    x=prefix["x"]
    s=torch.from_numpy(prefix["s"])
    d=s.new_tensor([r["d"] for r in data])
    tr,_,test=groups(data,"combined")
    idx=[r["j"] for r in test]
    fit=[r["j"] for r in tr]
    _,p,v,ok=propagate(s,d)
    normal=torch.linalg.cross(p,v)
    u=torch.linalg.cross(normal/normal.norm(dim=1,keepdim=True),p)
    q=decode(initial([r["target"] for r in data]))[0]
    angle=torch.atan2((q*u).sum(1),(q*p).sum(1))
    scale=(d**2*(1+torch.sinh(s.new_tensor(x[:,4])).abs())).clamp(min=1)
    y=(angle*p.norm(dim=1)/scale).numpy()
    xx=np.column_stack((x,d.numpy()))
    model=HistGradientBoostingRegressor(loss="absolute_error",random_state=17,max_iter=80,max_leaf_nodes=12,early_stopping=False)
    model.fit(xx[fit],y[fit])
    phi=(s.new_tensor(model.predict(xx[idx]))*scale[idx]/p[idx].norm(dim=1))[:,None]
    tree=p[idx]*phi.cos()+u[idx]*phi.sin()
    terr=(tree-q[idx]).norm(dim=1).numpy()
    terr[~ok[idx].numpy()]=20000
    pred=esa(test)
    eerr=np.linalg.norm(pred-q[idx].numpy(),axis=1)
    eerr[(np.linalg.norm(pred,axis=1)<6378.135)|~np.isfinite(eerr)]=20000
    rows=[r for r in csv.DictReader((ROOT/"scores.csv").open()) if r["fold"]=="combined" and r["split"]=="test"]
    assert len(rows)==len(test)
    for r,t,a,b in zip(rows,test,terr,eerr):
        assert (r["id"],r["epoch"],int(r["h"]))==(t["id"],t["epoch"],t["h"])
        r.update(tree=a,esa=b)
    with (ROOT/"alternatives.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    for h in "137":
        a=np.array([[float(r[m]) for m in ("sgp4","esa","tree","neural")] for r in rows if r["h"]==h])
        print(h,len(a),np.median(a,0),a.mean(0))


if __name__=="__main__":
    main()
