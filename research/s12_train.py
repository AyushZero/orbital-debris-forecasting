"""Train bounded corrections through the S12 propagator. Resume by epoch."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from research.s12_model import ROOT, DATA, MASKS, Encoder, dataset, loss_one, physical, o

FIT = ROOT/"fit"
SEEDS = (12,13)
EPOCHS = 6


def create(arm,seed):
    torch.manual_seed(seed)
    net = Encoder(arm)
    return net, torch.optim.AdamW(net.parameters(),lr=.005,weight_decay=.01)


def restore(path,arm,seed):
    state = torch.load(path,weights_only=True,map_location="cpu")
    assert state["arm"]==arm and state["seed"]==seed
    net,opt = create(arm,seed)
    net.load_state_dict(state["model"])
    opt.load_state_dict(state["optimizer"])
    return net,opt,state["history"]


def order(indices,seed,epoch):
    return np.random.default_rng([seed,epoch]).permutation(indices)


def update(net,opt,inputs,data,idx,arm):
    opt.zero_grad()
    out = net(*(a[idx] for a in inputs))
    result = [loss_one(data[i],u,arm) for i,u in zip(idx,out)]
    loss = torch.stack([v for v,_ in result]).mean()
    loss.backward()
    norm = torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
    opt.step()
    return loss.item(), sum(n for _,n in result),norm.item()


def train(job):
    torch.set_num_threads(1)
    arm,seed = job
    dest = FIT/f"{arm}-{seed}"
    dest.mkdir(exist_ok=True)
    data,inputs,norm = dataset()
    ids = [i for i,r in enumerate(data) if r["split"]=="train" and {"1","3"}&r["targets"].keys()]
    assert len(ids)==107
    net,opt = create(arm,seed)
    history = []
    for epoch in range(1,EPOCHS+1):
        path = dest/f"epoch-{epoch}.pt"
        if path.exists():
            o.g.verify(dest/f"epoch-{epoch}.json")
            net,opt,history = restore(path,arm,seed)
            assert len(history)==epoch
            continue
        losses,failures,norms = [],0,[]
        shuffled = order(ids,seed,epoch)
        for offset in range(0,len(ids),16):
            idx = shuffled[offset:offset+16]
            loss,n,grad = update(net,opt,inputs,data,idx,arm)
            if epoch==2 and offset==0:
                replica,optimizer,_ = restore(dest/"epoch-1.pt",arm,seed)
                assert update(replica,optimizer,inputs,data,idx,arm)==(loss,n,grad)
                assert all(torch.equal(a,b) for a,b in zip(net.parameters(),replica.parameters()))
            losses.extend([loss]*len(idx))
            failures += n
            norms.append(grad)
        record = dict(arm=arm,seed=seed,epoch=epoch,loss=float(np.mean(losses)),failed=failures,
                      max_grad=max(norms),updates=len(norms),objects=len(losses))
        history.append(record)
        tmp = path.with_suffix(".tmp")
        torch.save(dict(model=net.state_dict(),optimizer=opt.state_dict(),history=history,
                        seed=seed,arm=arm,norm=norm,epoch=epoch),tmp)
        tmp.replace(path)
        o.receipt(dest/f"epoch-{epoch}.json",[path,FIT/"inputs.json"])
        print(record,flush=True)
    with torch.no_grad():
        u = net(*inputs).numpy()
    assert np.isfinite(u).all() and np.any(u[ids]!=0)
    choices = []
    for r,v in zip(data,u):
        shift,dp,area = physical(np.array(r["base"]),v)
        choices.append(dict(id=r["id"],split=r["split"],arm=arm,seed=seed,shift=shift,dp=dp,area=area))
    o.save_csv(dest/"choices.csv",choices)
    o.save_csv(dest/"history.csv",history)
    o.receipt(dest/"complete.json",[FIT/"inputs.json",dest/"choices.csv",dest/"history.csv",
                                     *dest.glob("epoch-*.pt"),*dest.glob("epoch-*.json")])
    return history


def main():
    FIT.mkdir(exist_ok=True)
    files = [p/(name+".json") for p in (DATA,ROOT/"check") for name in ("inputs","complete")]
    for p in files:
        o.g.verify(p)
    o.receipt(FIT/"inputs.json",files+[Path(__file__),Path("research/s12_model.py")])
    jobs = [(a,s) for a in MASKS for s in SEEDS]
    with ProcessPoolExecutor(6) as pool:
        histories = list(pool.map(train,jobs))
    o.save_csv(FIT/"history.csv",sum(histories,[]))
    o.receipt(FIT/"complete.json",[FIT/"inputs.json",FIT/"history.csv",
                                  *[FIT/f"{a}-{s}"/"complete.json" for a,s in jobs]])
    o.log("S12a3 six models trained and choices frozen. Verified first post-restart update per run.")


if __name__=="__main__":
    main()
