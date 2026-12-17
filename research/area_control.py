"""Isolate the encoder's object variation from a shift in the common drag scale."""
import sys
from pathlib import Path
import numpy as np
import torch
from debris.prepare import CLEAN,atomic
from debris.model import Hybrid
from debris.run import prefix,fingerprint
from debris.report import read
from research.encoder_analysis import EVENTS,DEST,ROOT
from research.extension import score
from research.catalogue_reference import save_csv
from research.tle_pool import records


@torch.no_grad()
def run(model,event):
    parent=DEST/model/event
    assert read(parent/"complete.json")["model"]==model
    dest=parent/"constant"
    dest.mkdir(exist_ok=True)
    base=ROOT/event/"seed0"/model
    cfg=read(base/"manifest.json")
    assert cfg["code"]==fingerprint(sorted(Path("debris").glob("*.py")))
    saved=read(parent/"manifest.json")
    train=cfg["train"]
    assert set(train).isdisjoint(saved["ids"])
    weights=torch.load(base/"checkpoint.pt",weights_only=True)["model"]
    net=Hybrid(model).eval()
    net.load_state_dict(weights)
    areas={}
    for k in train:
        info=prefix(np.load(CLEAN/f"{k}.npy"))
        if info is not None:
            areas[k]=float(net.area(info[1])[0])
    center=float(np.median(list(areas.values())))
    constant=Hybrid("fixed" if model=="encoder" else "density",reference=center).eval()
    constant.load_state_dict(weights)
    paths=[Path(__file__),base/"checkpoint.pt",parent/"scores.csv",Path("research/extension.py"),
           CLEAN/"weather.json",*[CLEAN/f"{k}.npy" for k in train+saved["ids"]]]
    conf=dict(train_areas=areas,center=center,hash=fingerprint(paths))
    stamp=dest/"manifest.json"
    if stamp.exists() and read(stamp)!=conf:
        raise ValueError("Changed inputs")
    atomic(stamp,conf)
    weather={int(k):v for k,v in read(CLEAN/"weather.json").items()}
    rows=[]
    for ref in records(parent/"scores.csv"):
        k=ref["id"]
        path=dest/f"{k}.json"
        if not path.exists():
            x=np.load(CLEAN/f"{k}.npy")
            row=score(x,weather,{"constant":constant})
            if "epoch" in row:
                assert float(ref["epoch"])==row["epoch"]
            if ref["status"]=="paired":
                row["individual_km"]=float(ref[model+"_error_km"])
            atomic(path,dict(id=k,**row))
        rows.append(read(path))
    save_csv(dest/"scores.csv",rows)
    valid=[r for r in rows if "individual_km" in r and "constant_error_km" in r]
    a,b=[np.array([r[k] for r in valid]) for k in ("constant_error_km","individual_km")]
    result=dict(model=model,event=event,train_n=len(areas),area=center,matched=len(valid),
        individual_failures=sum(r["status"]=="paired" and "individual_km" not in r for r in rows),
        constant_failures=sum(r["status"].startswith("failed") for r in rows),
        constant_median=np.median(a),individual_median=np.median(b),wins=int(sum(b<a)),
        median_paired_delta=np.median(b-a))
    atomic(dest/"complete.json",result)
    print(result,flush=True)


if __name__=="__main__":
    for model in ("encoder","joint"):
        for event in EVENTS:
            dest=DEST/model/event
            if not (dest/"complete.json").exists():
                print("Waiting for",dest)
                sys.exit(0)
            if not (dest/"constant/complete.json").exists():
                with Path("TASKS.md").open("a",encoding="utf8") as f:
                    f.write(f"\n- E09B running {model} {event}. Resume via python -m research.area_control.\n")
                run(model,event)
                result=read(dest/"constant/complete.json")
                with Path("TASKS.md").open("a",encoding="utf8") as f:
                    f.write(f"\n- E09B {model} {event} completed. {result['wins']} wins / {result['matched']} pairs against training-median control.\n")
    save_csv(DEST/"area-control.csv",[read(DEST/m/e/"constant/complete.json")
             for m in ("encoder","joint") for e in EVENTS])
