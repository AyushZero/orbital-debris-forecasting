"""Freeze both panels before forecasting."""
from unittest.mock import patch
from pathlib import Path
import numpy as np
import torch
from research.extension import rank
from research.s04_fit import PILOT, FACTORS, data, g, load, read, save_csv
from research.s04g_state import ROOT, OLD, receipt

TRANSFER = "cosmos1408"


def track(cloud,k):
    return np.load(data.CLEAN/(k+".npy"))


def fold(c):
    return "both2009" if c in ("iridium","cosmos2251") else c


def selection():
    files = [g.ROOT/"selection.csv",OLD/"test.csv",Path("results/sgp4-hybrid-v1/area-matched.csv")]
    excluded = {r["id"] for p in files for r in load(p)}
    for pattern in ("pilot*/**/manifest.json","extension/*/n64/manifest.json",
                    "area-extension/*/manifest.json","energy*/manifest.json","ablation-seed0/**/manifest.json"):
        for p in sorted(Path("results").glob(pattern)):
            m = read(p)
            files.append(p)
            for key in ("train","test","ids"):
                excluded.update(m.get(key,[]))
            for group in m.get("groups",{}).values():
                excluded.update(group)
    pool = data.REF/"events-30d.csv"
    files.append(pool)
    rows,flow = [],[]
    for c in (*data.EARLY,TRANSFER):
        parent = [r for r in load(pool) if r["cloud"]==c]
        eligible = [r for r in parent if r["status"]=="ok"]
        available = sorted((r for r in eligible if r["id"] not in excluded),key=lambda r:rank(r["id"]))
        count = 48 if c==TRANSFER else 32
        assert len(available)>=count
        flow.append(dict(cloud=c,parent=len(parent),eligible=len(eligible),available=len(available),n=count))
        for r in available[:count]:
            rows.append(dict(id=r["id"],cloud=c,origin=float(r["origin"]),epoch=float(r["epoch"])))
    assert len({r["id"] for r in rows})==144
    return rows,flow,files


@torch.no_grad()
def main():
    torch.set_num_threads(1)
    for path in (OLD/"inputs.json",OLD/"frozen.json",ROOT/"audit/complete.json"):
        g.verify(path)
    rows,flow,files = selection()
    train = load(OLD/"train.csv")
    assert not {r["id"] for r in train}.intersection(r["id"] for r in rows)
    sources = sorted(data.RAW.glob("gp-annual-*.csv"))
    files += [Path(__file__),Path("S04G_PROTOCOL.md"),OLD/"frozen.json",ROOT/"audit/complete.json",
              data.CLEAN/"weather.json",*sources,*[data.CLEAN/(r["id"]+".npy") for r in rows],
              *[PILOT/f/"seed0"/"joint"/"checkpoint.pt" for f in ("fengyun","both2009",TRANSFER)],
              *[data.OUT/"features"/(r["id"]+".json") for r in train]]
    receipt(ROOT/"inputs.json",files)
    folder = ROOT/"features"
    folder.mkdir(exist_ok=True)
    save_csv(ROOT/"flow.csv",flow)
    pending = [r for r in rows if not (folder/(r["id"]+".json")).exists()]
    if pending:
        with patch.object(data,"track",track):
            sats = data.extract(pending,sources)
        weather = {int(k):v for k,v in read(data.CLEAN/"weather.json").items()}
        for r in pending:
            k = r["id"]
            data.atomic(folder/(k+".json"),data.features(sats[k],weather))
    features = [read((data.OUT if i<len(train) else ROOT)/"features"/(r["id"]+".json"))
                for i,r in enumerate(train+rows)]
    tensors,norm = g.tensors(features,list(range(len(train))))
    assert norm==read(OLD/"norm.json")
    probs = []
    for seed in range(5):
        net = g.Selector()
        net.read[-1] = torch.nn.Linear(16,8)
        net.double()
        net.load_state_dict(torch.load(OLD/"fit"/f"control-{seed}.pt",weights_only=True)["model"])
        probs.append(net(*tensors).numpy()[len(train):])
    for i,j in enumerate(np.mean(probs,axis=0).argmax(1)):
        prior = features[len(train)+i]["prior"]
        rows[i].update(prior=prior,factor=FACTORS[j],control=np.clip(prior*FACTORS[j],.002,.2))
    save_csv(ROOT/"choices.csv",rows)
    receipt(ROOT/"frozen.json",[ROOT/"inputs.json",ROOT/"flow.csv",ROOT/"choices.csv",*folder.glob("*.json")])


if __name__=="__main__":
    main()
