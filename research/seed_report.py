"""Verify the seed sweep, summarize training variation and replay larger event holdouts."""
import sys
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from collections import Counter
from unittest.mock import patch
import numpy as np
import torch
from debris.prepare import CLEAN,atomic
from debris.report import read
from debris.run import fingerprint
from debris.model import Hybrid
from research.seed_engine import ROOT,ORDER,MODELS,MODES
from research.seed_sweep import files
from research.compiled_orbit import propagate
from research import extension
from research.catalogue_reference import save_csv
from research.tle_pool import records
from research.encoder_analysis import DEST as OLD

OUT=ROOT/"supplement"
EVENTS=ORDER[:3]


def log(msg):
    print(msg,flush=True)
    with Path("TASKS.md").open("a",encoding="utf8") as f:
        f.write("\n- E09C "+msg+"\n")


def verify():
    done=read(ROOT/"complete.json")
    assert len(set(done["jobs"]))==100
    rows=[]
    checks=[]
    parity=[]
    for fold in ORDER:
        for mode in MODES:
            data=read(ROOT/fold/f"aggregate-{mode}.json")
            for h,models in data["metrics"].items():
                assert set(models)==set(MODELS)
                for model,entry in models.items():
                    med=entry.get("median_km",{})
                    rows.append(dict(fold=fold,weather=mode,horizon=h,model=model,
                        min_pairs=min(entry["pairs"]),max_pairs=max(entry["pairs"]),
                        mean_of_medians=med.get("mean"),sample_sd=med.get("sample_sd"),
                        **{f"s{i}":v for i,v in enumerate(med.get("seeds",[]))}))
        for seed in range(5):
            parent=ROOT/fold/f"seed{seed}"
            for model in MODELS:
                folder=parent/model
                receipt=read(folder/"verified.json")
                assert receipt["hash"]==fingerprint(files(folder))
                j=f"{fold}/seed{seed}/{model}"
                assert j in done["jobs"]
                checks.append(dict(job=j,updates=receipt["updates"],failed_arcs=receipt["failed"],
                                   failed_endpoints=receipt["counts"].get("integration_failed",0)))
                if (folder/"parity.json").exists():
                    p=read(folder/"parity.json")
                    assert p["position_m"]<100 and p["weight"]<1e-5
                    parity.append(dict(job=j,**p))
    assert len(parity)==22
    save_csv(ROOT/"summary.csv",rows)
    save_csv(ROOT/"audit.csv",checks)
    save_csv(ROOT/"parity.csv",parity)
    log(f"Verified {len(checks)} jobs and {len(parity)} reference comparisons. "
        f"{sum(r['updates'] for r in checks)} updates, {sum(r['failed_arcs'] for r in checks)} failed training arcs, "
        f"{sum(r['failed_endpoints'] for r in checks)} failed forecast endpoints.")


@lru_cache(maxsize=3)
def networks(fold):
    torch.set_num_threads(1)
    result={"fixed":Hybrid("fixed").eval()}
    for m in MODELS[1:]:
        for s in range(5):
            net=Hybrid(m).eval()
            net.load_state_dict(torch.load(ROOT/fold/f"seed{s}"/m/"checkpoint.pt",weights_only=True)["model"])
            result[f"{m}{s}"]=net
    return result


@lru_cache(maxsize=1)
def weather():
    return {int(k):v for k,v in read(CLEAN/"weather.json").items()}


def one(pair):
    fold,k=pair
    path=OUT/fold/(k+".json")
    if not path.exists():
        x=np.load(CLEAN/(k+".npy"))
        with patch.object(extension,"propagate",propagate):
            r=extension.score(x,weather(),networks(fold))
        atomic(path,dict(id=k,fold=fold,**r))
    return read(path)


def supplement(workers):
    OUT.mkdir(exist_ok=True)
    old={r["id"]:r for r in records(OLD/"matched.csv")}
    table=[]
    results=[]
    failures=[]
    max_diff=0.
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for fold in EVENTS:
            folder=OUT/fold
            folder.mkdir(exist_ok=True)
            src=Path("results/extension")/fold/"n64"
            ids=read(src/"manifest.json")["ids"]
            assert len(ids)==len(set(ids))==64
            pilot=read(ROOT/fold/"seed0/fixed/manifest.json")
            assert not set(ids)&set(pilot["test"]+pilot["train"])
            stamp=folder/"manifest.json"
            cfg=dict(ids=ids,hash=fingerprint([Path(__file__),Path("research/extension.py"),
               Path("research/compiled_orbit.py"),CLEAN/"weather.json",OLD/"matched.csv",
               *[CLEAN/(k+".npy") for k in ids],*[ROOT/fold/f"seed{s}"/m/"checkpoint.pt"
                for m in MODELS[1:] for s in range(5)]]))
            if stamp.exists() and read(stamp)!=cfg:
                raise ValueError("Changed inputs")
            atomic(stamp,cfg)
            log(f"Evaluating {fold} on 64 additional IDs. Resume via python -m research.seed_report {workers}.")
            rows=list(pool.map(one,[(fold,k) for k in ids]))
            save_csv(folder/"scores.csv",rows)
            assert [r["id"] for r in rows]==ids
            for r in rows:
                k=r["id"]
                if k in old:
                    assert float(old[k]["epoch"])==r["epoch"]
                    for m in MODELS:
                        name=m if m=="fixed" else m+"0"
                        diff=abs(float(old[k][m])-r[name+"_error_km"])
                        max_diff=max(diff,max_diff)
                        assert diff<.1
            for name in networks(fold):
                failures.append(dict(fold=fold,name=name,selected=64,
                    missing=sum(r["status"]=="missing" for r in rows),
                    short=sum(r["status"]=="short_prefix" for r in rows),
                    failed=sum("epoch" in r and name+"_error_km" not in r for r in rows),
                    scored=sum(name+"_error_km" in r for r in rows)))
            valid=[r for r in rows if r["id"] in old and r["status"]=="paired"]
            for r in valid:
                table.append(dict(fold=fold,id=r["id"],epoch=r["epoch"],sgp4=old[r["id"]]["sgp4"],
                    **{m:r[m+"_error_km"] for m in networks(fold)}))
            fixed=np.array([r["fixed_error_km"] for r in valid])
            sgp4=np.array([float(old[r["id"]]["sgp4"]) for r in valid])
            for m in MODELS[1:]:
                y=np.array([[r[f"{m}{s}_error_km"] for r in valid] for s in range(5)])
                med=np.median(y,axis=1)
                results.append(dict(event=fold,model=m,matched=len(valid),fixed=np.median(fixed),sgp4=np.median(sgp4),
                    mean_of_medians=np.mean(med),sd=np.std(med,ddof=1),better_seeds=int(sum(med<np.median(fixed))),
                    always_beats_fixed=int(np.all(y<fixed,axis=0).sum()),always_beats_sgp4=int(np.all(y<sgp4,axis=0).sum()),
                    **{f"s{s}":v for s,v in enumerate(med)}))
            save_csv(OUT/"matched.csv",table)
            save_csv(OUT/"summary.csv",results)
            save_csv(OUT/"coverage.csv",failures)
            log(f"{fold} complete. {len(valid)} cases matched across five seeds, all four variants and SGP4.")
    atomic(OUT/"complete.json",dict(matched=len(table),max_seed0_discrepancy_km=max_diff))


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Use assertions")
    verify()
    supplement(int(sys.argv[1]) if len(sys.argv)>1 else 1)
