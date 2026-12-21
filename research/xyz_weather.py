"""Hindsight-only density ablation. These outputs are never used for prediction."""
from research.dynamic_history import forcing
from research.xyz_predict import ROOT,OLD,torch,np,read,lock,nets,enrich
from research.dynamic_fit import pack,distance


@torch.no_grad()
def main():
    torch.set_num_threads(1)
    scores=[]
    for yr,f in ((2022,"later"),(2024,"modern")):
        rows=[enrich(r) for r in read(OLD/(f+".json")) if r["split"]=="validation"]
        x,d,b,p,u,q=pack(rows)
        means=[]
        for r in rows:
            baseline,_=forcing(r)
            future=np.concatenate([forcing(dict(r,origin=r["origin"]+86400*i))[0] for i in (15,30,45)])
            idx=np.floor(r["origin"]%86400/86400+r["days"]*nets()[0].nodes.numpy()).astype(int)
            means.append(future[idx]/baseline.mean())
        ratios=torch.tensor(np.stack(means))
        normal=[]
        oracle=[]
        for net in nets():
            normal.append(net(x,d,b))
            s,v,accel,_=net.dynamics(x,d,b)
            w=net.head(x).tanh()[:,4]
            density=1+(b[:,3:4]-1)*torch.exp(-d[:,None]*net.nodes/(3*w.exp()[:,None]))
            oracle.append(s+v*d+d.square()*(accel/density*ratios*(1-net.nodes)*net.weights).sum(1))
        est,alt=[distance(torch.stack(group).mean(0),p,u,q).numpy() for group in (normal,oracle)]
        for r,a,z in zip(rows,est,alt):
            scores.append(dict(year=yr,h=r["h"],id=r["id"],high=bool(r["x"][0]>.4),normal=float(a),hindsight=float(z)))
        for h in (7,30):
            idx=d.numpy()>20 if h==30 else d.numpy()<10
            print(yr,h,np.median(est[idx]),np.median(alt[idx]),sum(alt[idx]<est[idx]),sum(idx),flush=True)
    lock(ROOT/"weather-diagnostic.json",scores)


if __name__=="__main__":
    main()
