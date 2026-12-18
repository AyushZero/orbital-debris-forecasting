"""Replay all S18 weights and lock guarded choices before scoring."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
from research import s15_score as prior
from research.s18_train import ROOT, FIT, CELLS, SEEDS, JOBS, base, o, seal

DEST = ROOT/"score"
METHODS = (*CELLS, *(f"{c}-{k}" for c,k in JOBS))


def guard(row, value):
    return value if row["status"] == "ok" else row["base"]


@torch.no_grad()
def predict():
    jobs = {}
    for cell in CELLS:
        rows,x,norm = base.fold(cell)
        for k in SEEDS:
            folder = FIT/cell/f"short-joint-{k}"
            path = folder/"epoch-6.pt"
            model,_,hist = base.old.restore(path,"joint",k)
            assert len(hist)==6 and torch.load(path,weights_only=True)["norm"]==norm
            saved = o.load(folder/"choices.csv")
            for r,s,u in zip(rows,saved,model(*x).numpy(),strict=True):
                assert r["id"]==s["id"]
                p = base.old.physical(np.array(r["base"]),u)
                np.testing.assert_allclose(p,[float(s[a]) for a in ("shift","dp","area")],
                                           atol=1e-10,rtol=0)
                if r["split"]=="collision":
                    row,choices = jobs.setdefault(r["id"],(r,{}))
                    for field in ("origin","status","base","cloud"):
                        np.testing.assert_equal(row[field],r[field])
                    choices[f"{cell}-{k}"] = guard(r,p.tolist())
        for r,c in jobs.values():
            c[cell] = guard(r,np.mean([c[f"{cell}-{k}"] for k in SEEDS],axis=0).tolist())
    assert len(jobs)==105
    return jobs


def one(job):
    with patch.multiple(prior,DEST=DEST,METHODS=METHODS):
        return prior.one(job)


def main():
    torch.set_num_threads(1)
    DEST.mkdir(exist_ok=True)
    files = [FIT/"inputs.json", FIT/"complete.json", prior.DEST/"complete.json",
             prior.DEST/"locked.json", *[FIT/c/f"short-joint-{k}/complete.json" for c,k in JOBS]]
    for p in files:
        o.g.verify(p)
    seal(DEST/"inputs.json",files+[Path(__file__),Path("research/s15_score.py"),
                                  Path("research/s13_score.py")])
    jobs = predict()
    frozen = {k:c for k,(_,c) in jobs.items()}
    path = DEST/"choices.json"
    if path.exists():
        assert o.read(path)==frozen
    else:
        o.atomic(path,frozen)
    seal(DEST/"locked.json",[DEST/"inputs.json",path])
    rows = [r for r in o.load(prior.DEST/"individual.csv") if r["method"] in ("s13","coupled")]
    coverage = o.load(prior.DEST/"coverage.csv")
    counts = {r["id"]:r for r in coverage}
    assert counts.keys()==jobs.keys()
    with ProcessPoolExecutor(6) as pool:
        for i,(k,result) in enumerate(zip(jobs,pool.map(one,jobs.values())),1):
            assert all(str(v)==counts[k][key] for key,v in result["coverage"].items())
            for s in result["scores"]:
                assert s["id"]==k
                np.testing.assert_array_equal([s[a] for a in ("shift","dp","area")],
                                              frozen[k][s["method"]])
            rows.extend(result["scores"])
            if i%35==0:
                o.log(f"S18a2 {i}/105 guarded replays checked.")
    assert len(rows)==378*44
    o.save_csv(DEST/"coverage.csv",coverage)
    o.save_csv(DEST/"individual.csv",rows)
    seal(DEST/"complete.json",[DEST/"locked.json",DEST/"coverage.csv",DEST/"individual.csv",
                               *[DEST/(k+".json") for k in jobs]])
    o.log("S18a2 sealed 15876 guarded scores plus 756 reference scores.")


if __name__=="__main__":
    main()
