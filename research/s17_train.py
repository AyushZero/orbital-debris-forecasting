"""S17 per-fragment parameter gradients with identical S16 histories."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from functools import lru_cache
from unittest.mock import patch
import numpy as np
import torch
from research import s16_train as prev, s12_model as model
from research.s16_train import old,o,EXTRA

ROOT = Path("results/s17-v1")
FIT = ROOT/"fit-v2"
CELLS = ("LL","MM","LC","MC")
JOBS = [(c,k) for c in CELLS for k in old.SEEDS]


def fold(cell):
    return prev.fold(cell[0]*2)


def contributions(costs,net,clip):
    params = tuple(net.parameters())
    grads = torch.stack([torch.cat([t.flatten() for t in torch.autograd.grad(
        cost,params,retain_graph=True)]) for cost in costs])
    assert torch.isfinite(grads).all()
    norms = grads.norm(dim=1)
    weights = 1/norms.clamp_min(1.) if clip else torch.ones_like(norms)
    used = grads*weights[:,None]
    a,b = grads.sum(0),used.sum(0)
    cosine = torch.nn.functional.cosine_similarity(a,b,dim=0).item()
    loss = (torch.stack(costs)*weights).mean() if clip else torch.stack(costs).mean()
    return loss,norms,weights,cosine,used.mean(0)


def train(job):
    cell,seed = job
    torch.set_num_threads(1)
    folder = FIT/cell/f"short-joint-{seed}"
    folder.mkdir(parents=True,exist_ok=True)
    data,x,norm = fold(cell)
    ids = [i for i,r in enumerate(data) if old.selected(r)]
    extra = {r["id"]:r for r in data[-22:]}
    original = model.environment
    physics,weather = o.setup()

    @lru_cache(None)
    def environment(k):
        if k not in extra:
            return original(k)
        return o.inputs(physics,o.context(weather,extra[k]["origin"],8.*o.DAY,"persistence"))[0]

    net,opt = old.create("joint",seed)
    history = []
    for epoch in range(1,7):
        path = folder/f"epoch-{epoch}.pt"
        trace = folder/f"trace-{epoch}.csv"
        receipt = path.with_suffix(".json")
        if receipt.exists():
            o.g.verify(receipt)
            net,opt,history = old.restore(path,"joint",seed)
            assert len(history)==epoch
            continue
        indices = old.order(ids,seed,epoch)
        logs,grads = [],[]
        for j in range(0,len(ids),16):
            batch = indices[j:j+16]
            opt.zero_grad()
            pred = net(*(a[batch] for a in x))
            with patch.object(model,"environment",environment):
                runs = [old.loss_one(data[i],u,"joint","short") for i,u in zip(batch,pred)]
            loss,n,w,cos,expected = contributions([v for v,_ in runs],net,cell.endswith("C"))
            loss.backward()
            actual = torch.cat([p.grad.flatten() for p in net.parameters()])
            torch.testing.assert_close(actual,expected,rtol=1e-9,atol=1e-10)
            grad = float(torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True))
            grads.append(grad)
            opt.step()
            for ix,i in enumerate(batch):
                r = data[i]
                area = r["base"][2]+old.SCALE[2]*pred[ix,2].item()
                logs.append(dict(cell=cell,seed=seed,epoch=epoch,batch=j//16,id=r["id"],
                            high=int(np.expm1(5*r["context"][4])>370),status=r["status"],
                            cost=runs[ix][0].item(),failed=runs[ix][1],clamped=int(area<.002 or area>.2),
                            norm=n[ix].item(),weight=w[ix].item(),cosine=cos,batch_norm=grad))
        assert len(logs)==57
        history.append(dict(cell=cell,seed=seed,epoch=epoch,loss=float(np.mean([a["cost"] for a in logs])),
                            failed=sum(a["failed"] for a in logs),max_grad=max(grads),updates=len(grads)))
        if cell in ("LL","MM"):
            before = prev.FIT/cell/folder.name
            o.g.verify(before/receipt.name)
            prior = torch.load(before/path.name,weights_only=True)
            assert all(torch.equal(v,prior["model"][k]) for k,v in net.state_dict().items())
        o.save_csv(trace,logs)
        tmp = path.with_suffix(".tmp")
        torch.save(dict(arm="joint",cell=cell,seed=seed,epoch=epoch,model=net.state_dict(),
                        optimizer=opt.state_dict(),history=history,norm=norm),tmp)
        tmp.replace(path)
        o.receipt(receipt,[path,trace,FIT/"inputs.json"])
    with torch.no_grad():
        u = net(*x).numpy()
    rows = []
    for r,v in zip(data,u):
        shift,dp,area = old.physical(np.array(r["base"]),v)
        rows.append(dict(id=r["id"],split=r["split"],shift=shift,dp=dp,area=area))
    o.save_csv(folder/"choices.csv",rows)
    o.save_csv(folder/"history.csv",history)
    o.receipt(folder/"complete.json",[FIT/"inputs.json",folder/"choices.csv",folder/"history.csv",
                                       *folder.glob("epoch-*.pt"),*folder.glob("epoch-*.json")])
    print(history[-1],flush=True)
    return history


def main():
    FIT.mkdir(parents=True,exist_ok=True)
    paths = [d/(k+".json") for d in (old.DATA,EXTRA,prev.FIT) for k in ("inputs","complete")]
    paths.append(EXTRA/"locked.json")
    for p in paths:
        o.g.verify(p)
    o.receipt(FIT/"inputs.json",paths+[Path(__file__),Path("S17_PROTOCOL.md"),Path("research/s16_train.py")])
    with ProcessPoolExecutor(4) as pool:
        histories = list(pool.map(train,JOBS))
    o.save_csv(FIT/"history.csv",sum(histories,[]))
    o.receipt(FIT/"complete.json",[FIT/"inputs.json",FIT/"history.csv",
              *[FIT/c/f"short-joint-{s}/complete.json" for c,s in JOBS]])
    o.log("S17a1 eight models frozen and 24 control checkpoint weights verified.")


if __name__=="__main__":
    main()
