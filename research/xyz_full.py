"""Resumable direct Cartesian training with validation on disjoint development objects."""
from research.xyz_train import (ROOT,OLD,read,lock,data,model,gradient,propagate,setup,enrich,encode,
                                FAIL,ProcessPoolExecutor,torch,nn,np,Path,digest,time,argparse)
from research.xyz_predict import one,weights,Satrec,transform,observed
from research.dynamic_forecast import geometry
from research.arc_motion import atomic


def extra(r):
    x=transform([observed(Satrec.twoline2rv(*p)) for p in r["tle"]])[:,:7]
    hs=sorted(r["epochs"],key=int)
    d=[(r["epochs"][h]-r["origin"])/86400 for h in hs]
    rows=[]
    for h,z in zip(hs,geometry(x,d)):
        if z["p"] is None:
            continue
        y=observed(Satrec.twoline2rv(*r["labels"][h]))
        assert y[0]==r["epochs"][h]
        rows.append(enrich(encode(dict(z,id=r["id"],h=int(h),split="train",cloud=r["cloud"],
                      truth=(transform([y])[0,1:4]/1000).tolist()))))
    return rows


def additions(pool):
    path=ROOT/"extra-training.json"
    if not path.exists():
        items=[]
        for year in (2022,2024):
            labels=read(ROOT/f"labels-{year}.json")
            for r in read(ROOT/f"inputs-{year}.json"):
                if r["split"]=="train":
                    items.append(dict(r,labels=labels[r["id"]]))
        rows=[s for group in pool.map(extra,items) for s in group]
        lock(path,rows)
    return read(path)


def validate(job):
    r,out=job
    args=setup(r)
    def err(z):
        p=propagate(args,r,z)
        return FAIL if p is None else float(np.linalg.norm(p-r["truth"]))
    return dict(id=r["id"],h=r["h"],year=r["year"],direct=err(out),baseline=err(np.zeros(2)),
                sgp4=float(np.linalg.norm(np.subtract(r["truth"],r["sgp4"]))) if r["sgp4"] else FAIL)


def run(smoke,workers):
    torch.set_num_threads(1)
    torch.manual_seed(271)
    folder=ROOT/("smoke" if smoke else "direct-full")
    folder.mkdir(exist_ok=True)
    net=model()
    opt=torch.optim.AdamW(net.parameters(),lr=.002)
    with ProcessPoolExecutor(workers) as pool:
        rows=data()+additions(pool)
        val=[enrich(dict(r,year=y)) for y,f in ((2022,"later"),(2024,"modern"))
             for r in read(OLD/(f+".json")) if r["split"]=="validation"]
        assert all(r["split"]=="train" for r in rows)
        ids={r["id"] for r in rows}
        assert ids.isdisjoint(r["id"] for r in val)
        assert ids.isdisjoint(r["id"] for r in read(ROOT/"forecasts.json"))
        if smoke:
            rows=rows[-32:]
            val=val[:8]+val[-8:]
        x=torch.tensor([r["x"] for r in rows],dtype=torch.double)
        order=np.random.default_rng(271).permutation(len(rows))
        sources=[Path(__file__),Path("research/xyz_train.py"),Path("research/cartesian_ode.py"),
                 ROOT/"extra-training.json",*[OLD/(f+".json") for f in ("original","later","modern")]]
        lock(folder/"plan.json",dict(n=len(rows),validation=len(val),files={str(p):digest(p) for p in sources}))
        ck=folder/"resume.pt"
        start=0
        if ck.exists():
            obj=torch.load(ck,map_location="cpu",weights_only=True)
            net.load_state_dict(obj["model"])
            opt.load_state_dict(obj["opt"])
            start=obj["done"]
        print("Training",len(rows),"validation",len(val),"completed",start,flush=True)
        t=time.monotonic()
        for j in range(start,len(rows),32):
            idx=order[j:j+32]
            opt.zero_grad()
            out=net(x[idx])
            grads=list(pool.map(gradient,[(rows[i],v) for i,v in zip(idx,out.detach().numpy())]))
            out.backward(torch.tensor(grads,dtype=torch.double).clamp(-10,10)/len(idx))
            nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
            done=j+len(idx)
            if done%256==0 or done==len(rows):
                tmp=folder/"resume.tmp"
                torch.save(dict(model=net.state_dict(),opt=opt.state_dict(),done=done),tmp)
                tmp.replace(ck)
                print(done,len(rows),round(time.monotonic()-t,1),"seconds",flush=True)
        lock(folder/"weights.json",{k:v.tolist() for k,v in net.state_dict().items()})
        with torch.no_grad():
            out=weights(folder/"weights.json")(torch.tensor([r["x"] for r in val],dtype=torch.double))
        results=list(pool.map(validate,zip(val,out.numpy()),chunksize=2))
        lock(folder/"validation.json",results)
        for h in (7,30):
            sub=[r for r in results if r["h"]==h]
            for m in ("direct","baseline","sgp4"):
                a=np.array([r[m] for r in sub])
                print(h,m,len(a),"median mean p90 failures",np.round([np.median(a),a.mean(),np.quantile(a,.9),sum(a==FAIL)],3))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--smoke",action="store_true")
    args=parser.parse_args()
    run(args.smoke,args.workers)
