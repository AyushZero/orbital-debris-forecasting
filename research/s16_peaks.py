"""Reconstruct the maximum output gradient in each run and check against real RK4."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch
import torch
import numpy as np
from research.s16_train import ROOT,FIT,JOBS,old,o,fold,prev,derivatives
from research.s12_model import integrate,FIXED,physical

OUT = ROOT/"peaks"


def check(job):
    cell,seed = job
    torch.set_num_threads(1)
    folder = FIT/cell/f"short-joint-{seed}"
    o.g.verify(folder/"checked.json")
    peak = max((a for e in range(1,7) for a in o.load(folder/f"trace-{e}.csv")),key=lambda a:float(a["norm"]))
    e,h = int(peak["epoch"]),int(peak["horizon"])
    data,x,_ = fold(cell)
    if e==1:
        net,opt = old.create("joint",seed)
    else:
        o.g.verify(folder/f"epoch-{e-1}.json")
        net,opt,_ = old.restore(folder/f"epoch-{e-1}.pt","joint",seed)
    indices = old.order([i for i,r in enumerate(data) if old.selected(r)],seed,e)
    base,weather = o.setup()
    cached = prev.model.environment
    extra = {r["id"]:r for r in data[-22:]}

    @lru_cache(None)
    def env(k):
        if k not in extra:
            return cached(k)
        return o.inputs(base,o.context(weather,extra[k]["origin"],8.*o.DAY,"persistence"))[0]

    with patch.object(prev.model,"environment",env):
        for j in range(0,len(indices),16):
            batch = indices[j:j+16]
            opt.zero_grad()
            pred = net(*(f[batch] for f in x))
            ids = [data[i]["id"] for i in batch]
            if peak["id"] in ids:
                ix = ids.index(peak["id"])
                r = data[batch[ix]]
                u = pred[ix].detach().numpy()
                break
            costs = [old.loss_one(data[i],z,"joint","short")[0] for i,z in zip(batch,pred)]
            torch.stack(costs).mean().backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
            opt.step()
        p = physical(np.array(r["base"]),u)
        pos,jac = old.rollout(r,p,[h],(0,1,2))
        target = np.array(r["targets"][str(h)])
        err = pos[0]-target[1:4]/1000
        grad = derivatives(err,jac[0],p[2])
        np.testing.assert_allclose(grad,[float(peak[k]) for k in ("phase","dp","area")],rtol=1e-8,atol=1e-9)
        start = np.array(r["origin"])
        y = o.elements(torch.tensor(start[1:])).numpy()
        y[5] += p[0]/np.linalg.norm(start[1:4])
        y[0] += p[1]

        def loss(step):
            area = p[2]+step*old.SCALE[2]
            assert .002<area<.2
            z = integrate(y,0.,target[0]-start[0],60.,area,env(r["id"]),FIXED,False)[0]
            d = (o.cartesian(torch.tensor(z)).numpy()[:3]-target[1:4])/1000
            return np.log1p(d@d)

        rows = []
        for step in (.001,.0001,.00001):
            fd = (loss(step)-loss(-step))/(2*step)
            rows.append(dict(cell=cell,seed=seed,id=r["id"],epoch=e,horizon=h,step=step,
                             area=p[2],analytic=grad[2],numeric=fd,relative=abs(fd/grad[2]-1)))
        return rows


def main():
    OUT.mkdir(exist_ok=True)
    files = [FIT/"complete.json",ROOT/"report/complete.json"]
    for p in files:
        o.g.verify(p)
    o.receipt(OUT/"inputs.json",files+[Path(__file__)])
    with ProcessPoolExecutor(4) as pool:
        rows = sum(pool.map(check,JOBS),[])
    o.save_csv(OUT/"verification.csv",rows)
    o.receipt(OUT/"complete.json",[OUT/"inputs.json",OUT/"verification.csv"])


if __name__=="__main__":
    main()
