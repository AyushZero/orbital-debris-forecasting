"""Locked 30-day replication on extra objects from a held-out cloud."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np
import torch

from debris.fast_forecast import propagate
from debris.model import Hybrid
from debris.prepare import CLEAN, DAY, atomic
from debris.report import read
from debris.run import context, prefix, fingerprint
from research.catalogue_reference import error_metrics, label, save_csv


def rank(key):
    return hashlib.sha256(key.encode()).digest()


def select(index, fold, original, count):
    return sorted((k for k,c in index.items() if c==fold and k not in original),key=rank)[:count]


def paired_summary(rows):
    eligible = [row for row in rows if row["status"]=="paired"]
    out = dict(counts=Counter(row["status"] for row in rows))
    if not eligible:
        return out
    a,b = (np.array([row[k+"_error_km"] for row in eligible]) for k in ("fixed","density"))
    delta = b-a
    rng = np.random.default_rng(42)
    samples = rng.integers(0,len(delta),size=(5000,len(delta)))
    out.update(fixed_median_km=float(np.median(a)),density_median_km=float(np.median(b)),
               median_paired_delta_km=float(np.median(delta)),mean_paired_delta_km=float(delta.mean()),
               wins=int(sum(delta<0)),ties=int(sum(delta==0)),
               descriptive_object_bootstrap_95pct_km=np.quantile(
                   np.median(delta[samples],axis=1),[.025,.975]).tolist())
    return out


@torch.no_grad()
def score(track,weather,nets):
    info = prefix(track)
    if info is None:
        return dict(status="short_prefix")
    i,features = info
    j = label(track,i,30)
    if j is None:
        return dict(status="missing")
    row,target = track[i],track[j]
    duration = target[0]-row[0]
    env = context(weather,row,duration,"persistence")
    stops = [*range(DAY,int(duration),DAY),duration]
    record = dict(status="paired",epoch=target[0],actual_days=duration/DAY)
    failed = []
    for name,model in nets.items():
        area,_ = model.area(features)
        try:
            final = list(propagate(model,torch.tensor(row[1:7]),env,area,stops,60.))[-1]
            metrics = error_metrics(final.numpy(),target[1:7])
            record.update({name+"_"+k:v for k,v in metrics.items()})
        except ArithmeticError:
            failed.append(name)
    if failed:
        record["status"] = "failed_"+"_".join(failed)
    return record


def main(fold,count):
    base = Path("results/pilot")/fold/"seed0"
    cfg = read(base/"density/manifest.json")
    fixed = read(base/"fixed/manifest.json")
    for model in ("fixed","density"):
        read(base/model/"complete.json")
    if any(v!=fixed[k] for k,v in cfg.items() if k!="model"):
        raise ValueError("Incompatible pilot settings")
    if cfg["disable"] or cfg["step"]!=60 or not cfg["fast"] or cfg["fold"]!=fold:
        raise ValueError("Unsupported pilot settings")
    if cfg["code"]!=fingerprint(sorted(Path("debris").glob("*.py"))):
        raise ValueError("Source code differs from the pilot")
    checkpoint = base/"density/checkpoint.pt"
    index = read(CLEAN/"index.json")
    ids = select(index,fold,set(cfg["test"]),count)
    if set(ids)&set(cfg["train"]) or len(ids)!=count:
        raise ValueError("Unexpected overlap or insufficient objects")
    output = Path("results/extension")/fold/f"n{count}"
    output.mkdir(parents=True,exist_ok=True)
    inputs = [checkpoint,Path(__file__),Path("research/catalogue_reference.py"),
              CLEAN/"index.json",CLEAN/"weather.json"]+[CLEAN/f"{k}.npy" for k in ids]
    config = dict(ids=ids,fold=fold,checkpoint=str(checkpoint),hash=fingerprint(inputs),
                  excluded_pilot=cfg["test"],weather="persistence",horizon_days=30,seed=0)
    manifest = output/"manifest.json"
    if manifest.exists() and read(manifest)!=config:
        raise ValueError("Extension input mismatch")
    atomic(manifest,config)
    nets = {k:Hybrid(k,reference=cfg["reference"]).eval() for k in ("fixed","density")}
    nets["density"].load_state_dict(torch.load(checkpoint,weights_only=True)["model"])
    weather = {int(k):v for k,v in read(CLEAN/"weather.json").items()}
    rows = []
    for i,key in enumerate(ids):
        path = output/f"{key}.json"
        if not path.exists():
            atomic(path,dict(id=key,**score(np.load(CLEAN/f"{key}.npy"),weather,nets)))
        rows.append(read(path))
        if (i+1)%8==0:
            print(fold,i+1,len(ids),flush=True)
    save_csv(output/"scores.csv",rows)
    summary = paired_summary(rows)
    atomic(output/"summary.json",summary)
    print(summary)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fold",choices=["cosmos1408","fengyun"])
    parser.add_argument("--count",type=int,default=64)
    args = parser.parse_args()
    main(args.fold,args.count)
