"""Chronological S04 selector for S08, with a separate all-training transfer fit."""
from pathlib import Path
import sys
from unittest.mock import patch
import numpy as np
import torch
from research.s07_crossfit import OLD,data,g,costs,FACTORS,load,read,save_csv,seal,receipt,log

ROOT = Path("results/s08-v1")
EARLY = ("iridium","cosmos2251")


def forward(train,targets):
    assert not {r["id"] for r in train}.intersection(r["id"] for r in targets)
    return max(float(r["epoch"]) for r in train)<min(float(r["origin"]) for r in targets)


def main(panel):
    torch.set_num_threads(1)
    assert panel in ("dev","collision","transfer")
    folder = ROOT/panel/"model"
    folder.mkdir(parents=True,exist_ok=True)
    grid = load(OLD/"train.csv")
    meta = {r["id"]:r for r in load(g.ROOT/"selection.csv")}
    train = [r for r in grid if panel=="transfer" or r["cloud"]=="fengyun"]
    assert len(train)==(146 if panel=="transfer" else 41)
    feature_dir = data.OUT/"features" if panel=="dev" else ROOT/panel/"features"
    targets = ([meta[r["id"]] for r in grid if r["cloud"] in EARLY] if panel=="dev"
               else load(ROOT/panel/"prefixes.csv"))
    assert forward([meta[r["id"]] for r in train],targets)
    paths = [data.OUT/"features"/(r["id"]+".json") for r in train]
    paths += [feature_dir/(r["id"]+".json") for r in targets]
    source = [Path(__file__),Path("S08_PROTOCOL.md"),OLD/"train.csv",g.ROOT/"selection.csv",
              Path(g.__file__),Path("research/area2_fit.py"),Path("research/s04_fit.py")]
    if panel!="dev":
        source += [ROOT/panel/"prefixes.csv",Path("S08B_PROTOCOL.md")]
    fit = folder if panel=="dev" else (OLD if panel=="transfer" else ROOT/"dev/model")
    if fit!=folder:
        source += [fit/"norm.json",*[fit/"fit"/f"control-{seed}.pt" for seed in range(5)]]
    receipt(folder/"inputs.json",source+paths)
    features = [read(p) for p in paths]
    ids = list(range(len(train)))
    inputs,norm = g.tensors(features,ids)
    seal(folder/"norm.json",norm)
    if fit==folder:
        (fit/"fit").mkdir(exist_ok=True)
        errors = np.array([[float(r[str(i)] or g.FAIL_KM) for i in range(8)] for r in train])
        obj = torch.tensor(costs(errors)["control"])
        with patch.object(g,"ROOT",fit),patch.object(g,"log",lambda s:log(s.replace("G02","S08a1"))):
            for seed in range(5):
                g.fit_seed("control",seed,inputs,obj,ids)
    assert norm==read(fit/"norm.json")
    probs = []
    with torch.no_grad():
        for seed in range(5):
            net = g.Selector()
            net.read[-1] = torch.nn.Linear(16,8)
            net.double()
            state = torch.load(fit/"fit"/f"control-{seed}.pt",weights_only=True)
            assert state["epoch"]==120
            net.load_state_dict(state["model"])
            probs.append(net(*inputs).numpy()[len(ids):])
    choices = []
    for i,j in enumerate(np.mean(probs,axis=0).argmax(1)):
        r = targets[i]
        prior = features[len(ids)+i]["prior"]
        choices.append(dict(id=r["id"],cloud=r["cloud"],origin=r["origin"],prior=prior,
                            index=j,area=np.clip(prior*FACTORS[j],.002,.2)))
    save_csv(folder/"choices.csv",choices)
    save_csv(folder/"train.csv",[meta[r["id"]] for r in train])
    receipt(folder/"complete.json",[folder/"inputs.json",folder/"norm.json",*folder.glob("*.csv"),
                                    *folder.glob("fit/*.pt")])
    log(f"S08 {panel} {len(train)} training and {len(choices)} chronological decisions verified.")


if __name__=="__main__":
    main(sys.argv[1])
