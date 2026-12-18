"""Freeze predictions from the original all-training control."""
from pathlib import Path
from unittest.mock import patch
import numpy as np
import torch
from research.s07_crossfit import ROOT,OLD,data,load,read,receipt,FACTORS,g,save_csv,log
from research.s07_reserve import DEST,EVENT
from research.s04g_state import atomic

FROZEN = ROOT/"frozen"


def track(c,k):
    return np.load((DEST/"tracks" if c==EVENT else data.CLEAN)/(k+".npy"))


@torch.no_grad()
def main():
    torch.set_num_threads(1)
    FROZEN.mkdir(exist_ok=True)
    for p in (DEST/"inputs.json",DEST/"complete.json",OLD/"frozen.json",ROOT/"orbit/report.json"):
        g.verify(p)
    train = load(OLD/"train.csv")
    rows = [dict(id=r["id"],cloud=r["cloud"],origin=float(r["origin"]),epoch=float(r["epoch"]))
            for r in load(DEST/"selected.csv")]
    assert len(rows)==len({r["id"] for r in rows})==120
    for p in (OLD/"train.csv",OLD/"test.csv",Path("results/s04g-v1/choices.csv"),g.ROOT/"selection.csv"):
        assert not {r["id"] for r in rows}.intersection(r["id"] for r in load(p))
    sources = sorted(data.RAW.glob("gp-annual-20[01]*.csv"))+[DEST/"elements.csv"]
    paths = [Path(__file__),Path("S07B_PROTOCOL.md"),DEST/"complete.json",OLD/"frozen.json",
             ROOT/"orbit/report.json",data.CLEAN/"weather.json",*sources,
             *[data.CLEAN/(r["id"]+".npy") for r in rows if r["cloud"]!=EVENT],
             *[data.OUT/"features"/(r["id"]+".json") for r in train]]
    receipt(FROZEN/"inputs.json",paths)
    pending = [r for r in rows if not (FROZEN/(r["id"]+".json")).exists()]
    if pending:
        with patch.object(data,"track",track):
            sats = data.extract(pending,sources)
        weather = {int(k):v for k,v in read(data.CLEAN/"weather.json").items()}
        for r in pending:
            k = r["id"]
            atomic(FROZEN/(k+".json"),data.features(sats[k],weather))
    feats = [read((data.OUT/"features" if i<len(train) else FROZEN)/(r["id"]+".json"))
             for i,r in enumerate(train+rows)]
    tensors,norm = g.tensors(feats,list(range(len(train))))
    assert norm==read(OLD/"norm.json")
    probs = []
    for seed in range(5):
        net = g.Selector()
        net.read[-1] = torch.nn.Linear(16,8)
        net.double()
        net.load_state_dict(torch.load(OLD/"fit"/f"control-{seed}.pt",weights_only=True)["model"])
        probs.append(net(*tensors).numpy()[len(train):])
    for i,j in enumerate(np.mean(probs,axis=0).argmax(1)):
        prior = feats[len(train)+i]["prior"]
        rows[i].update(prior=prior,index=j,area=np.clip(prior*FACTORS[j],.002,.2))
    save_csv(FROZEN/"choices.csv",rows)
    receipt(FROZEN/"complete.json",[FROZEN/"inputs.json",FROZEN/"choices.csv",
                                   *[FROZEN/(r["id"]+".json") for r in rows]])
    log("S07b1 120 prefix choices and protocol frozen.")


if __name__=="__main__":
    main()
