"""Replay frozen S12 networks and score with the real-valued solver."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import torch
from research.s12_train import FIT, SEEDS, EPOCHS, restore
from research.s12_model import ROOT, DATA, MASKS, o, dataset, physical, environment, FIXED, integrate

DEST = ROOT/"score"


@torch.no_grad()
def replay():
    data,x,norm = dataset()
    choices = [dict(raw=np.array([0.,0.,.08]),coupled=np.array(r["base"])) for r in data]
    for arm in MASKS:
        for seed in SEEDS:
            name = f"{arm}-{seed}"
            folder = FIT/name
            o.g.verify(folder/"complete.json")
            path = folder/f"epoch-{EPOCHS}.pt"
            net,_,history = restore(path,arm,seed)
            assert torch.load(path,weights_only=True)["norm"]==norm and len(history)==EPOCHS
            frozen = o.load(folder/"choices.csv")
            assert len(frozen)==len(data)
            for r,c,row,u in zip(data,choices,frozen,net(*x).numpy()):
                assert row["id"]==r["id"] and row["split"]==r["split"]
                c[name] = physical(c["coupled"],u)
                np.testing.assert_allclose(c[name],[float(row[k]) for k in ("shift","dp","area")],
                                           rtol=0,atol=1e-10)
        for c in choices:
            c[arm] = np.mean([c[f"{arm}-{s}"] for s in SEEDS],axis=0)
    return list(zip(data,choices))


def score(job):
    r,choices = job
    path = DEST/(r["id"]+".json")
    if path.exists():
        return o.read(path)
    start = np.array(r["origin"])
    initial = o.elements(torch.tensor(start[1:])).numpy()
    env = environment(r["id"])
    rows = []
    for name,(shift,dp,area) in choices.items():
        y = initial.copy()
        y[5] += shift/np.linalg.norm(start[1:4])
        y[0] += dp
        for horizon,target in r["targets"].items():
            dt = target[0]-start[0]
            row = dict(id=r["id"],split=r["split"],cloud=r["cloud"],status=r["status"],
                       method=name,horizon=int(horizon),days=dt/o.DAY,shift=shift,dp=dp,area=area,
                       failed=1,km=o.g.FAIL_KM,radial=None,along=None,normal=None)
            try:
                z = integrate(y,0.,dt,60.,area,env,FIXED,False)[0]
                v = o.rtn(o.cartesian(torch.tensor(z)).numpy(),np.array(target[1:]))
                row.update(failed=0,km=np.linalg.norm(v),radial=v[0],along=v[1],normal=v[2])
            except ArithmeticError:
                pass
            rows.append(row)
    o.atomic(path,rows)
    return rows


def main():
    torch.set_num_threads(1)
    DEST.mkdir(exist_ok=True)
    files = [p/(name+".json") for p in (DATA, ROOT/"check", FIT) for name in ("inputs","complete")]
    for path in files:
        o.g.verify(path)
    o.receipt(DEST/"inputs.json",files+[Path(__file__)])
    jobs = replay()
    rows = []
    with ProcessPoolExecutor(5) as pool:
        for i,((r,c),scores) in enumerate(zip(jobs,pool.map(score,jobs)),1):
            assert len(scores)==len(c)*len(r["targets"])
            assert all(s["id"]==r["id"] for s in scores)
            rows.extend(scores)
            if i%32==0:
                o.log(f"S12b1 {i} score checkpoints verified.")
    o.save_csv(DEST/"individual.csv",rows)
    o.receipt(DEST/"complete.json",[DEST/"inputs.json",DEST/"individual.csv",
                                   *[DEST/(r["id"]+".json") for r,c in jobs]])
    o.log(f"S12b1 all six networks reproduced frozen choices. {len(rows)} scores verified.")


if __name__=="__main__":
    main()
