"""Post hoc constant-area controls and frozen SGP4 phase transfer on the new events."""
import csv
from pathlib import Path
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
import joblib
import torch
from astropy.time import Time
from sgp4.api import Satrec
from threadpoolctl import threadpool_limits
from debris.model import Hybrid
from debris.prepare import CLEAN,atomic,transform
from debris.report import read
from debris.run import fingerprint,prefix
from research.extension import score
from research.transfer_score import load_models,PILOT
from research.transfer_data import root,EVENTS
from research.finish_pilots import DEST
from research.phase_ml import OUT as PHASE,rotate,matrix
from research.sgp4_states import features
from research.tle_pool import records
from research.catalogue_reference import save_csv
from research.adaptation_audit import intervals

OUT=Path("results/external-controls")
PHASE_DIR=PHASE/"30d-cosmos1408"
VARIANTS=("encoder","joint")


@lru_cache(maxsize=1)
def setup():
    models=load_models()
    constants={}
    for k in VARIANTS:
        cfg=read(DEST/k/"cosmos1408/constant/manifest.json")
        assert set(cfg["train_areas"])<=set(read(PILOT/k/"manifest.json")["train"])
        assert cfg["center"]==np.median(list(cfg["train_areas"].values()))
        net=Hybrid("fixed" if k=="encoder" else "density",reference=cfg["center"]).eval()
        net.load_state_dict(models[k].state_dict())
        constants[k]=net
    weather=read(CLEAN/"weather.json")
    return constants,{int(k):v for k,v in weather.items()}


def run_item(item):
    name,k=item
    dest=OUT/name/f"{k}.json"
    if not dest.exists():
        models,weather=setup()
        row=score(np.load(root(name)/"tracks"/f"{k}.npy"),weather,models)
        atomic(dest,dict(id=k,**row))
    return read(dest)


def phase_inputs(name,refs):
    sats={}
    with (root(name)/"elements.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            k=row["id"]
            if k in refs and float(row["epoch"])==float(refs[k]["origin"]):
                sats[k]=Satrec.twoline2rv(row["one"],row["two"])
                assert sats[k].satnum==int(k)
    weather=read(CLEAN/"weather.json")
    features_list=[]
    raw=[]
    truth=[]
    times=Time([float(r["epoch"]) for r in refs.values()],format="unix")
    for (k,r),jd,frac in zip(refs.items(),times.jd1,times.jd2):
        sat=sats[k]
        x=np.load(root(name)/"tracks"/f"{k}.npy")
        i=prefix(x)[0]
        assert x[i,0]==float(r["origin"])
        j=np.searchsorted(x[:,0],float(r["epoch"]))
        assert x[j,0]==float(r["epoch"])
        truth.append(x[j,1:4]/1000)
        features_list.append(features(x[:i+1],sat,weather))
        code,p,v=sat.sgp4(jd,frac)
        assert code==0
        raw.append((x[j,0],*p,*v,sat.bstar))
    state=transform(raw)[:,1:7]/1000
    y=np.array(truth)
    np.testing.assert_allclose(np.linalg.norm(state[:,:3]-y,axis=1),[float(r["sgp4_km"]) for r in refs.values()],atol=1e-6)
    for k in ("basic","history"):
        model=joblib.load(PHASE_DIR/f"{k}.joblib")
        assert model["ref"]=="base"
        d=model["model"].predict(matrix(features_list,model["features"]))
        for row,err in zip(refs.values(),np.linalg.norm(rotate(state,d)-y,axis=1)):
            row[k+"_km"]=err


def main(workers):
    OUT.mkdir(exist_ok=True)
    check=read(Path("results/transfer-audit/complete.json"))
    assert check["events"]==list(EVENTS)
    paths=[Path(__file__),Path("research/extension.py"),Path("research/phase_ml.py"),
           Path("research/sgp4_states.py"),CLEAN/"weather.json",
           *[PHASE_DIR/f"{n}.joblib" for n in ("basic","history")],
           *[DEST/k/"cosmos1408/constant/manifest.json" for k in VARIANTS],
           *[PILOT/k/"checkpoint.pt" for k in VARIANTS]]
    summary=[]
    with ProcessPoolExecutor(max_workers=workers) as pool, threadpool_limits(limits=1):
        for event in EVENTS:
            folder=OUT/event
            folder.mkdir(exist_ok=True)
            src=root(event)/"frozen/scores.csv"
            refs={r["id"]:r for r in records(src) if r["days"]=="30"}
            assert not set(refs)&set(read(CLEAN/"index.json"))
            cfg=dict(ids=list(refs),hash=fingerprint(paths+[src,root(event)/"elements.csv",
                *[root(event)/"tracks"/f"{key}.npy" for key in refs]]))
            stamp=folder/"manifest.json"
            if stamp.exists() and read(stamp)!=cfg:
                raise ValueError("Inputs changed")
            atomic(stamp,cfg)
            phase_inputs(event,refs)
            save_csv(folder/"phase.csv",list(refs.values()))
            jobs=[(event,k) for k in refs]
            for i,row in enumerate(pool.map(run_item,jobs),1):
                ref=refs[row["id"]]
                assert row["epoch"]==float(ref["epoch"])
                for k in VARIANTS:
                    if k+"_error_km" in row:
                        ref["constant_"+k+"_km"]=row[k+"_error_km"]
                if i%64==0:
                    print(event,i,flush=True)
            save_csv(folder/"scores.csv",list(refs.values()))
            for method,baseline in (("encoder","constant_encoder"),("joint","constant_joint"),
                                    ("basic","sgp4"),("history","sgp4")):
                pairs=[r for r in refs.values() if baseline+"_km" in r]
                a,b=[np.array([float(r[k+"_km"]) for r in pairs]) for k in (baseline,method)]
                lo,hi=intervals(a,b)
                summary.append(dict(event=event,model=method,baseline=baseline,eligible=len(refs),
                   matched=len(b),wins=int(sum(b<a)),median_model=np.median(b),median_baseline=np.median(a),
                   median_paired_delta=np.median(b-a),median_difference=np.median(b)-np.median(a),low=lo,high=hi))
            save_csv(OUT/"summary.csv",summary)
            if not (folder/"complete.json").exists():
                atomic(folder/"complete.json",dict(rows=len(refs)))
                with Path("TASKS.md").open("a",encoding="utf8") as f:
                    f.write(f"\n- V07 {event} controls complete. {len(refs)} cases. See results/external-controls/summary.csv.\n")
    atomic(OUT/"complete.json",dict(comparisons=len(summary)))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,default=1)
    main(parser.parse_args().workers)
