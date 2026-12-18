"""Verify diagonal controls and score only new forecasts."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch
import torch
from research import s15_score as prior
from research.s17_train import ROOT, FIT, CELLS, JOBS, fold, o

DEST = ROOT/"score"
NEW = tuple(c+s for c in ("LC","MC") for s in ("","-free","-12","-13"))


def one(job):
    with patch.multiple(prior,DEST=DEST,METHODS=NEW):
        return prior.one(job)


def rename(m):
    return m.replace("low","LL").replace("matched","MM")


def main():
    torch.set_num_threads(1)
    DEST.mkdir(exist_ok=True)
    files = [p/(s+".json") for p in (FIT,prior.DEST) for s in ("inputs","complete")]
    files += [prior.DEST/"locked.json",*[FIT/c/f"short-joint-{k}/complete.json" for c,k in JOBS]]
    for p in files:
        o.g.verify(p)
    o.receipt(DEST/"inputs.json",files+[Path(__file__),Path("research/s15_score.py"),
                                       Path("research/s13_score.py")])
    with patch.multiple(prior,FIT=FIT,ARMS=CELLS,fold=fold):
        jobs = prior.predictions()
    frozen = {k:c for k,(_,c) in jobs.items()}
    before = o.read(prior.DEST/"choices.json")
    assert frozen.keys()==before.keys()
    for k,c in before.items():
        assert all(frozen[k][rename(m)]==v for m,v in c.items())
    path = DEST/"choices.json"
    if path.exists():
        assert o.read(path)==frozen
    else:
        o.atomic(path,frozen)
    o.receipt(DEST/"locked.json",[DEST/"inputs.json",path])
    rows = [dict(r,method=rename(r["method"])) for r in o.load(prior.DEST/"individual.csv")]
    coverage = o.load(prior.DEST/"coverage.csv")
    counts = {r["id"]:r for r in coverage}
    with ProcessPoolExecutor(5) as pool:
        for i,(k,result) in enumerate(zip(jobs,pool.map(one,jobs.values())),1):
            assert all(str(v)==counts[k][key] for key,v in result["coverage"].items())
            rows.extend(result["scores"])
            if i%35==0:
                o.log(f"S17a2 {i}/105 new forecast checkpoints verified.")
    assert len(rows)==378*18
    o.save_csv(DEST/"coverage.csv",coverage)
    o.save_csv(DEST/"individual.csv",rows)
    o.receipt(DEST/"complete.json",[DEST/"locked.json",DEST/"coverage.csv",DEST/"individual.csv",
                                    *[DEST/(k+".json") for k in jobs]])
    o.log("S17a2 reused 3780 identical S15 controls and scored 3024 gradient-controlled forecasts.")


if __name__=="__main__":
    main()
