"""Chronological S13 fit. Use no collision targets for optimization."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from datetime import datetime, timezone
import numpy as np
import torch
from research.s12_train import create, restore, order, SEEDS, EPOCHS
from research.s12_model import DATA, MASKS, SCALE, physical, tensors, rollout, o

ROOT = Path("results/s13-v1")
FIT = ROOT/"fit"
SCHEDULES = {"short":(1,3), "long":(1,3,7)}
JOBS = [(s,a,k) for s in SCHEDULES for a in MASKS for k in SEEDS]


def selected(r):
    return r["split"]=="train" and bool({"1","3"} & r["targets"].keys())


def fold():
    rows = []
    for rec in o.load(DATA/"split.csv"):
        r = o.read(DATA/(rec["id"]+".json"))
        assert r["id"]==rec["id"] and r["cloud"]==rec["cloud"]
        r["split"] = "train" if r["cloud"]=="fengyun" else "collision"
        if r["split"]=="collision":
            r["targets"] = {}
        r.pop("coverage")
        rows.append(r)
    train = [i for i,r in enumerate(rows) if r["split"]=="train"]
    assert len(train)==41 and len({r["id"] for r in rows})==len(rows)==146
    x,norm = tensors(rows,train)
    return rows,x,norm


def chronology(rows):
    fit = [r for r in rows if selected(r)]
    test = [r for r in rows if r["split"]=="collision"]
    assert {r["cloud"] for r in test}=={"iridium","cosmos2251"}
    latest_origin = max(r["origin"][0] for r in rows if r["split"]=="train")
    first = min(r["origin"][0] for r in test)
    result = {}
    iso = lambda t:datetime.fromtimestamp(t,timezone.utc).isoformat()
    for s,hs in SCHEDULES.items():
        epochs = [r["targets"][str(h)][0] for r in fit for h in hs if str(h) in r["targets"]]
        assert max(latest_origin,max(epochs))<first
        result[s] = dict(fit=len(fit),labels=len(epochs),latest_label=iso(max(epochs)),
                         latest_origin=iso(latest_origin),earliest_test=iso(first))
    return result


def loss_one(r,u,arm,schedule):
    assert selected(r)
    hs = [h for h in SCHEDULES[schedule] if str(h) in r["targets"]]
    raw = torch.tensor(r["base"],dtype=torch.double)+u*torch.from_numpy(SCALE)
    params = torch.cat((raw[:2],raw[2:].clamp(.002,.2)))
    cols = tuple(i for i,b in enumerate(MASKS[arm]) if b)
    pos,jac = rollout(r,params.detach().numpy(),hs,cols)
    target = np.array([r["targets"][str(h)][1:4] for h in hs])/1000
    ok = np.isfinite(pos).all(1)
    error = torch.from_numpy((pos-target)[ok])+torch.from_numpy(jac[ok])@(params-params.detach())
    failed = int(sum(~ok))
    cost = torch.log1p(error.square().sum(1)).sum()+failed*np.log1p(o.g.FAIL_KM**2)
    return cost/len(hs)+.01*u.square().sum(),failed


def train(job):
    torch.set_num_threads(1)
    schedule,arm,seed = job
    folder = FIT/f"{schedule}-{arm}-{seed}"
    folder.mkdir(exist_ok=True)
    data,x,norm = fold()
    ids = [i for i,r in enumerate(data) if selected(r)]
    net,opt = create(arm,seed)
    history = []
    for epoch in range(1,EPOCHS+1):
        path = folder/f"epoch-{epoch}.pt"
        seal = path.with_suffix(".json")
        if seal.exists():
            o.g.verify(seal)
            net,opt,history = restore(path,arm,seed)
            assert len(history)==epoch and history[-1]["schedule"]==schedule
            continue
        losses,grads,failed = [],[],0
        indices = order(ids,seed,epoch)
        for j in range(0,len(ids),16):
            idx = indices[j:j+16]
            opt.zero_grad()
            pred = net(*(a[idx] for a in x))
            costs = [loss_one(data[i],u,arm,schedule) for i,u in zip(idx,pred)]
            loss = torch.stack([c for c,_ in costs]).mean()
            loss.backward()
            grads.append(float(torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)))
            opt.step()
            failed += sum(n for _,n in costs)
            losses.extend([loss.item()]*len(idx))
        history.append(dict(schedule=schedule,arm=arm,seed=seed,epoch=epoch,objects=len(losses),
                            updates=len(grads),loss=float(np.mean(losses)),max_grad=max(grads),failed=failed))
        tmp = path.with_suffix(".tmp")
        torch.save(dict(model=net.state_dict(),optimizer=opt.state_dict(),arm=arm,schedule=schedule,
                        seed=seed,epoch=epoch,norm=norm,history=history),tmp)
        tmp.replace(path)
        o.receipt(seal,[path,FIT/"inputs.json"])
    with torch.no_grad():
        u = net(*x).numpy()
    assert np.isfinite(u).all() and np.any(u[ids]!=0)
    choices = []
    for r,v in zip(data,u):
        shift,dp,area = physical(np.array(r["base"]),v)
        choices.append(dict(id=r["id"],split=r["split"],shift=shift,dp=dp,area=area))
    o.save_csv(folder/"choices.csv",choices)
    o.save_csv(folder/"history.csv",history)
    o.receipt(folder/"complete.json",[FIT/"inputs.json",folder/"choices.csv",folder/"history.csv",
                                        *folder.glob("epoch-*.pt"),*folder.glob("epoch-*.json")])
    print(history[-1],flush=True)
    return history


def main():
    FIT.mkdir(parents=True,exist_ok=True)
    sources = [DATA/"inputs.json",DATA/"complete.json"]
    for p in sources:
        o.g.verify(p)
    o.receipt(FIT/"inputs.json",sources+[Path(__file__),Path("S13_PROTOCOL.md"),
              Path("research/s12_train.py"),Path("research/s12_model.py"),Path("research/area2_fit.py")])
    data,_,_ = fold()
    info = chronology(data)
    print(info,flush=True)
    o.atomic(FIT/"chronology.json",info)
    o.save_csv(FIT/"split.csv",[dict(id=r["id"],cloud=r["cloud"],split=r["split"],
                                      optimized=int(selected(r))) for r in data])
    with ProcessPoolExecutor(6) as pool:
        histories = list(pool.map(train,JOBS))
    o.save_csv(FIT/"history.csv",sum(histories,[]))
    o.receipt(FIT/"complete.json",[FIT/"inputs.json",FIT/"split.csv",FIT/"chronology.json",FIT/"history.csv",
              *[FIT/f"{s}-{a}-{k}"/"complete.json" for s,a,k in JOBS]])
    o.log("S13a1/b1 all 12 fits and collision choices frozen before scoring.")


if __name__=="__main__":
    main()
