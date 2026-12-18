"""S16 paired factorial refits with per-target trajectory derivatives."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import numpy as np
import torch
from research import s15_train as prev
from research.s15_train import o, old, EXTRA

ROOT = Path("results/s16-v1")
FIT = ROOT/"fit"
CELLS = ("LL","MM","LM","ML")
POP = {"L":"low","M":"matched"}
JOBS = [(c,s) for c in CELLS for s in old.SEEDS]


def normalize(rows,norm):
    n = max(len(r["series"]) for r in rows)
    seq = np.zeros((len(rows),n,7))
    mask = np.zeros((len(rows),n,1))
    for j,r in enumerate(rows):
        a = np.array(r["series"])
        seq[j,:len(a)] = np.clip((a-norm["mean"])/norm["std"],-5,5)
        mask[j,:len(a)] = 1.
    ctx = np.array([r["context"] for r in rows])
    return tuple(torch.tensor(a) for a in (seq,np.clip((ctx-norm["context_mean"])/norm["context_std"],-5,5),mask))


def fold(cell):
    rows,x,norm = prev_fold(POP[cell[0]])
    if cell[0]!=cell[1]:
        norm = prev_fold(POP[cell[1]])[2]
    features = normalize(rows,norm)
    if cell[0]==cell[1]:
        assert all(torch.equal(a,b) for a,b in zip(features,x))
    return rows,features,norm


prev_fold = prev.fold
original_rollout = old.rollout


def derivatives(err,jac,area):
    g = 2*err@jac*old.SCALE/(1+err@err)
    if area<.002 or area>.2:
        g[2] = 0.
    return g


def train(job):
    cell,seed = job
    folder = FIT/cell/f"short-joint-{seed}"
    folder.mkdir(parents=True,exist_ok=True)
    calls = sum((folder/f"epoch-{e}.json").exists() for e in range(1,7))*57
    trace = []
    original_loss = old.loss_one
    raw_area = None

    def loss(r,u,arm,schedule):
        nonlocal raw_area
        raw_area = r["base"][2]+u.detach()[2].item()*old.SCALE[2]
        return original_loss(r,u,arm,schedule)

    def observed(r,p,hs,cols):
        nonlocal calls
        pos,J = original_rollout(r,p,hs,cols)
        epoch = calls//57+1
        for i,h in enumerate(hs):
            ok = np.isfinite(pos[i]).all()
            err = pos[i]-np.array(r["targets"][str(h)][1:4])/1000
            grad = derivatives(err,J[i],raw_area) if ok else np.zeros(3)
            assert np.isfinite(grad).all()
            trace.append(dict(cell=cell,seed=seed,epoch=epoch,id=r["id"],horizon=h,
                              failed=int(not ok),clamped=int(raw_area<.002 or raw_area>.2),
                              phase=grad[0],dp=grad[1],area=grad[2],norm=np.linalg.norm(grad)))
        calls += 1
        if calls%57==0:
            assert len(trace)==98
            o.save_csv(folder/f"trace-{epoch}.csv",trace)
            trace.clear()
        return pos,J

    with patch.multiple(prev,FIT=FIT,fold=fold),patch.multiple(old,loss_one=loss,rollout=observed):
        history = prev.train(job)
    assert calls==342
    paths = [folder/f"trace-{e}.csv" for e in range(1,7)]
    for e,(path,r) in enumerate(zip(paths,history),1):
        logs = o.load(path)
        assert len(logs)==98 and sum(int(a["failed"]) for a in logs)==r["failed"]
        if cell[0]==cell[1]:
            before = prev.FIT/POP[cell[0]]/folder.name
            o.g.verify(before/f"epoch-{e}.json")
            a,b = [torch.load(d/f"epoch-{e}.pt",weights_only=True) for d in (folder,before)]
            assert a["norm"]==b["norm"] and a["history"]==b["history"]
            assert all(torch.equal(t,b["model"][k]) for k,t in a["model"].items())
    o.receipt(folder/"checked.json",[folder/"complete.json",*paths])
    return history


def main():
    FIT.mkdir(parents=True,exist_ok=True)
    paths = [d/(key+".json") for d in (prev.FIT,old.DATA,EXTRA) for key in ("inputs","complete")]
    paths.append(EXTRA/"locked.json")
    for p in paths:
        o.g.verify(p)
    o.receipt(FIT/"inputs.json",paths+[Path(__file__),Path("S16_PROTOCOL.md"),Path("research/s15_train.py")])
    for c in CELLS:
        rows,_,norm = fold(c)
        assert old.chronology(rows)["short"]==o.read(prev.FIT/"chronology.json")[POP[c[0]]]
        d = FIT/c
        d.mkdir(exist_ok=True)
        o.atomic(d/"norm.json",norm)
        o.receipt(d/"inputs.json",[FIT/"inputs.json",d/"norm.json"])
    with ProcessPoolExecutor(4) as pool:
        results = list(pool.map(train,JOBS))
    o.save_csv(FIT/"history.csv",sum(results,[]))
    files = [FIT/c/f"short-joint-{s}/checked.json" for c,s in JOBS]
    o.receipt(FIT/"complete.json",[FIT/"inputs.json",FIT/"history.csv",*files])
    o.log("S16a1 eight refits sealed, all 24 original epoch model states and histories reproduced.")


if __name__=="__main__":
    main()
