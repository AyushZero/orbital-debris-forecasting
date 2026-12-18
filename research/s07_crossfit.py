"""Out-of-fold S04 control predictions on training histories only."""
from pathlib import Path
from unittest.mock import patch
import numpy as np
import torch
from research.s04_fit import ROOT as OLD, data, g, costs, load, read, save_csv, FACTORS, log, seal
from research.extension import rank
from research.s04g_state import receipt

ROOT = Path("results/s07-v1")


def folds(rows):
    result = {}
    for cloud in data.EARLY:
        ids = sorted((r["id"] for r in rows if r["cloud"]==cloud),key=rank)
        result.update({k:i%3 for i,k in enumerate(ids)})
    return np.array([result[r["id"]] for r in rows])


def main():
    torch.set_num_threads(1)
    dest = ROOT/"crossfit"
    dest.mkdir(parents=True,exist_ok=True)
    rows = load(OLD/"train.csv")
    ids = {r["id"] for r in rows}
    assert len(ids)==len(rows)==146 and all(r["split"]=="fit" for r in rows)
    assert not ids.intersection(r["id"] for p in (OLD/"test.csv",Path("results/s04g-v1/choices.csv")) for r in load(p))
    paths = [data.OUT/"features"/(r["id"]+".json") for r in rows]
    receipt(dest/"inputs.json",[Path(__file__),Path("S07_PROTOCOL.md"),OLD/"train.csv",
            Path(g.__file__),Path("research/area2_fit.py"),Path("research/s04_fit.py"),*paths])
    features = [read(p) for p in paths]
    errors = np.array([[float(r[str(i)] or g.FAIL_KM) for i in range(8)] for r in rows])
    obj = torch.tensor(costs(errors)["control"])
    split = folds(rows)
    choices = []
    for f in range(3):
        train = np.flatnonzero(split!=f).tolist()
        held = np.flatnonzero(split==f)
        tensors,norm = g.tensors(features,train)
        folder = dest/str(f)
        (folder/"fit").mkdir(parents=True,exist_ok=True)
        seal(folder/"norm.json",norm)
        with patch.object(g,"ROOT",folder),patch.object(g,"log",lambda s: None):
            probs = [g.fit_seed("control",seed,tensors,obj,train)[held] for seed in range(5)]
        for i,j in zip(held,np.mean(probs,axis=0).argmax(1)):
            r = rows[i]
            area = float(np.clip(features[i]["prior"]*FACTORS[j],.002,.2))
            choices.append(dict(id=r["id"],cloud=r["cloud"],fold=f,area=area,index=j))
        log(f"S07a1 fold {f} trained on {len(train)}, held {len(held)}.")
    assert len(choices)==len({r["id"] for r in choices})==146
    save_csv(dest/"choices.csv",choices)
    models = list(dest.glob("*/fit/*.pt"))
    assert len(models)==15
    receipt(dest/"complete.json",[dest/"inputs.json",dest/"choices.csv",*dest.glob("*/norm.json"),*models])


if __name__=="__main__":
    main()
