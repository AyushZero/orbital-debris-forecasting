"""Train with matched histories and occasional unreliable initializers."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import numpy as np
import torch
from research import s13_train as old
from research.s13_train import o, fold, selected, SEEDS, EPOCHS, DATA, create, order, restore, loss_one

ROOT = Path("results/s14-v1")
FIT = ROOT/"fit"
ARMS = {"joint":"joint","state":"state","area":"area","drop":"joint","jitter":"joint"}
JOBS = [(name,k) for name in ARMS for k in SEEDS]


def digest(k,test=False):
    return sha256(("S14/"+("test/" if test else "train/")+k).encode()).digest()


def slot(k,epoch,name):
    j = (digest(k)[0]+epoch-1)%6
    if j<2 or (j<4 and name=="jitter") or (j>=4 and name=="drop"):
        return "native"
    return "drop" if j<4 else ("plus" if j==4 else "minus")


def change(r,case,test=False):
    if case=="native":
        return r
    assert r["status"]=="ok"
    if case=="drop":
        base,code = [0.,0.,.08],"withheld"
    else:
        assert case in ("plus","minus")
        signs = np.array([1 if b%2 else -1 for b in digest(r["id"],test)[1:4]])
        delta = signs*np.array([500.,10.,.01])*(1.5 if test else 1.)
        v = np.array(r["base"])+(delta if case=="plus" else -delta)
        v[2] = np.clip(v[2],.002,.2)
        base,code = v.tolist(),"ok"
    return dict(r,base=base,status=code,context=r["context"][:-4]+base+[int(code=="ok")])


def inputs(rows,x,norm):
    raw = np.array([r["context"] for r in rows])
    ctx = (raw-norm["context_mean"])/norm["context_std"]
    return x[0],torch.tensor(np.clip(ctx,-5,5)),x[2]


def train(job):
    name,seed = job
    arm = ARMS[name]
    torch.set_num_threads(1)
    dest = FIT/f"{name}-{seed}"
    dest.mkdir(exist_ok=True)
    data,x,norm = fold()
    ids = [i for i,r in enumerate(data) if selected(r)]
    assert len(ids)==35 and all(data[i]["status"]=="ok" for i in ids)
    net,opt = create(arm,seed)
    history = []
    for epoch in range(1,EPOCHS+1):
        path = dest/f"epoch-{epoch}.pt"
        seal = path.with_suffix(".json")
        if seal.exists():
            o.g.verify(seal)
            net,opt,history = restore(path,arm,seed)
            assert len(history)==epoch and history[-1]["name"]==name
            continue
        rows = [change(r,slot(r["id"],epoch,name)) if selected(r) else r for r in data]
        features = inputs(rows,x,norm)
        losses,grads,failed = [],[],0
        idx = order(ids,seed,epoch)
        for j in range(0,len(idx),16):
            batch = idx[j:j+16]
            opt.zero_grad()
            pred = net(*(a[batch] for a in features))
            costs = [loss_one(rows[i],u,arm,"short") for i,u in zip(batch,pred)]
            loss = torch.stack([v for v,_ in costs]).mean()
            loss.backward()
            grads.append(float(torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)))
            opt.step()
            losses.extend([loss.item()]*len(batch))
            failed += sum(n for _,n in costs)
        history.append(dict(name=name,arm=arm,seed=seed,epoch=epoch,objects=len(losses),updates=len(grads),
                            loss=float(np.mean(losses)),max_grad=max(grads),failed=failed))
        tmp = path.with_suffix(".tmp")
        torch.save(dict(model=net.state_dict(),optimizer=opt.state_dict(),arm=arm,seed=seed,name=name,
                        epoch=epoch,norm=norm,history=history),tmp)
        tmp.replace(path)
        o.receipt(seal,[path,FIT/"inputs.json"])
    o.save_csv(dest/"history.csv",history)
    o.receipt(dest/"complete.json",[FIT/"inputs.json",dest/"history.csv",
                                     *dest.glob("epoch-*.pt"),*dest.glob("epoch-*.json")])
    print(history[-1],flush=True)
    return history


def main():
    FIT.mkdir(exist_ok=True,parents=True)
    files = [p/(s+".json") for p in (DATA,old.FIT) for s in ("inputs","complete")]
    for p in files:
        o.g.verify(p)
    o.receipt(FIT/"inputs.json",files+[Path(__file__),Path("S14_PROTOCOL.md")])
    data,x,norm = fold()
    assert old.chronology(data)==o.read(old.FIT/"chronology.json")
    assert torch.equal(inputs(data,x,norm)[1],x[1])
    cycle = []
    for r in data:
        if selected(r):
            for name in ARMS:
                for epoch in range(1,EPOCHS+1):
                    case = slot(r["id"],epoch,name)
                    shift,dp,area = change(r,case)["base"]
                    cycle.append(dict(id=r["id"],name=name,epoch=epoch,case=case,shift=shift,dp=dp,area=area))
    o.save_csv(FIT/"cycle.csv",cycle)
    with ProcessPoolExecutor(5) as pool:
        histories = list(pool.map(train,JOBS))
    o.save_csv(FIT/"history.csv",sum(histories,[]))
    o.receipt(FIT/"complete.json",[FIT/"inputs.json",FIT/"history.csv",FIT/"cycle.csv",
                                  *[FIT/f"{a}-{k}"/"complete.json" for a,k in JOBS]])
    o.log("S14a1 ten fits sealed on the Fengyun training histories.")


if __name__=="__main__":
    main()
