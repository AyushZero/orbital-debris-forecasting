"""Joint collision holdout, balanced across the two parent clouds."""
from pathlib import Path

import numpy as np
import torch

from debris.model import Hybrid
from debris.prepare import CLEAN, atomic
from debris.report import read
from debris.run import fingerprint, FOLDS
from research.catalogue_reference import save_csv
from research.extension import score, select, paired_summary


@torch.no_grad()
def main():
    base = Path("results/pilot/both2009/seed0")
    dest = Path("results/extension/both2009/n64")
    dest.mkdir(parents=True,exist_ok=True)
    cfg = read(base/"density/manifest.json")
    fixed = read(base/"fixed/manifest.json")
    for variant in ("fixed","density"):
        read(base/variant/"complete.json")
    if any(v!=fixed[k] for k,v in cfg.items() if k!="model"):
        raise ValueError("Pilot configuration mismatch")
    if cfg["code"]!=fingerprint(sorted(Path("debris").glob("*.py"))):
        raise ValueError("Pilot implementation differs")
    if cfg["disable"] or cfg["step"]!=60 or not cfg["fast"] or cfg["fold"]!="both2009":
        raise ValueError("Unexpected dynamics")
    index = read(CLEAN/"index.json")
    groups = FOLDS["both2009"]
    ids = [key for cloud in groups for key in select(index,cloud,set(cfg["test"]),32)]
    if set(ids)&set(cfg["train"]+cfg["test"]) or len(ids)!=64:
        raise ValueError("Incorrect selection")
    if any(index[key] in groups for key in cfg["train"]):
        raise ValueError("Training contains an object from the held-out event")
    checkpoint = base/"density/checkpoint.pt"
    inputs = [checkpoint,Path(__file__),Path("research/catalogue_reference.py"),
              Path("research/extension.py"),CLEAN/"index.json",CLEAN/"weather.json"]
    signature = fingerprint(inputs+[CLEAN/f"{key}.npy" for key in ids])
    manifest = dest/"manifest.json"
    settings = dict(ids=ids,excluded_pilot=cfg["test"],seed=0,hash=signature,weather="persistence",
                    horizon_days=30,fold="both2009",checkpoint=str(checkpoint))
    if manifest.exists() and settings!=read(manifest):
        raise ValueError("Frozen inputs changed")
    atomic(manifest,settings)
    nets = {name:Hybrid(name,reference=cfg["reference"]).eval() for name in ("fixed","density")}
    nets["density"].load_state_dict(torch.load(checkpoint,weights_only=True)["model"])
    weather = {int(k):v for k,v in read(CLEAN/"weather.json").items()}
    rows = []
    for i,key in enumerate(ids):
        path = dest/f"{key}.json"
        if not path.exists():
            atomic(path,dict(id=key,cloud=index[key],**score(np.load(CLEAN/f"{key}.npy"),weather,nets)))
        rows.append(read(path))
        if (i+1)%8==0:
            print(i+1,len(ids),flush=True)
    save_csv(dest/"scores.csv",rows)
    result = paired_summary(rows)
    result["by_parent"] = {g:paired_summary([r for r in rows if r["cloud"]==g]) for g in groups}
    atomic(dest/"summary.json",result)
    print(result)


if __name__=="__main__":
    main()
