"""Independent replay of paired networks on the locked collision sample."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch
import torch
import numpy as np
from research.s15_train import ROOT,FIT,ARMS,old,o,fold
from research import s13_score as ref

DEST = ROOT/"score"
METHODS = ("coupled","s13","low","matched","low-free","matched-free",
           "low-12","low-13","matched-12","matched-13")


@torch.no_grad()
def predictions():
    jobs = {}
    for arm in (*ARMS,"s13"):
        rows,x,norm = old.fold() if arm=="s13" else fold(arm)
        for seed in old.SEEDS:
            folder = (old.FIT if arm=="s13" else FIT/arm)/f"short-joint-{seed}"
            o.g.verify(folder/"complete.json")
            path = folder/f"epoch-{old.EPOCHS}.pt"
            model,_,history = old.restore(path,"joint",seed)
            assert torch.load(path,weights_only=True)["norm"]==norm
            saved = o.load(folder/"choices.csv")
            assert len(rows)==len(saved)
            for r,c,u in zip(rows,saved,model(*x).numpy()):
                assert r["id"]==c["id"]
                p = old.physical(np.array(r["base"]),u)
                np.testing.assert_allclose(p,[float(c[k]) for k in ("shift","dp","area")],atol=1e-10,rtol=0)
                if r["split"]=="collision":
                    item = jobs.setdefault(r["id"],(r,dict(coupled=r["base"])))
                    item[1][f"{arm}-{seed}"] = p.tolist()
        for r,c in jobs.values():
            mean = np.mean([c[f"{arm}-{s}"] for s in old.SEEDS],axis=0).tolist()
            c[arm+"-free"] = mean
            c[arm] = mean if r["status"]=="ok" else c["coupled"]
    assert len(jobs)==105
    return jobs


def one(job):
    with patch.multiple(ref,DEST=DEST,BASE=METHODS,ENSEMBLES=(),ALL=METHODS):
        return ref.one(job)


def main():
    torch.set_num_threads(1)
    DEST.mkdir(exist_ok=True)
    paths = [p/(key+".json") for p in (FIT,ref.DEST) for key in ("inputs","complete")]
    paths += [FIT/a/f"short-joint-{s}"/"complete.json" for a,s in [(a,k) for a in ARMS for k in old.SEEDS]]
    for p in paths:
        o.g.verify(p)
    o.receipt(DEST/"inputs.json",paths+[Path(__file__),Path("research/s13_score.py")])
    jobs = predictions()
    frozen = {k:c for k,(_,c) in jobs.items()}
    if (DEST/"choices.json").exists():
        assert o.read(DEST/"choices.json")==frozen
    else:
        o.atomic(DEST/"choices.json",frozen)
    o.receipt(DEST/"locked.json",[DEST/"inputs.json",DEST/"choices.json"])
    prior = {(s["id"],int(s["horizon"]),s["method"]):s for s in o.load(ref.DEST/"individual.csv")}
    rows,coverage = [],[]
    with ProcessPoolExecutor(5) as pool:
        for i,(k,result) in enumerate(zip(jobs,pool.map(one,jobs.values())),1):
            assert result["coverage"]["id"]==k
            coverage.append(result["coverage"])
            for s in result["scores"]:
                if s["method"] in ("coupled","s13"):
                    method = "short-joint" if s["method"]=="s13" and s["status"]=="ok" else "coupled"
                    b = prior[k,s["horizon"],method]
                    assert s["failed"]==int(b["failed"])
                    np.testing.assert_allclose(s["km"],float(b["km"]),rtol=1e-9,atol=1e-6)
                rows.append(s)
            if i%35==0:
                o.log(f"S15a4 {i}/105 collision replays checked.")
    assert len(rows)==378*len(METHODS)
    o.save_csv(DEST/"individual.csv",rows)
    o.save_csv(DEST/"coverage.csv",coverage)
    o.receipt(DEST/"complete.json",[DEST/"locked.json",DEST/"coverage.csv",DEST/"individual.csv",
                                    *[DEST/(k+".json") for k in jobs]])
    o.log(f"S15a4 verified S13 controls and sealed {len(rows)} scores.")


if __name__=="__main__":
    main()
