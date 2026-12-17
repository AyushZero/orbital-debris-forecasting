"""Checkpointed five-seed replication in the original fold and variant order."""
import time
from collections import Counter
from pathlib import Path
import numpy as np
import torch
from debris.prepare import atomic,CLEAN
from debris.report import read,report
from debris.run import prefix,matches,FOLDS,fingerprint
from debris.model import Hybrid
from debris.aggregate import aggregate
from research.seed_engine import accelerated,job,ROOT,ORDER,MODELS,MODES,parity,TAG


def log(message):
    print(message,flush=True)
    with Path("TASKS.md").open("a",encoding="utf8") as f:
        f.write("\n- E09 "+message+"\n")


def files(folder):
    return sorted(p for p in folder.rglob("*") if p.suffix in (".json",".pt") and p.name not in ("verified.json","parity.json"))


def verify(parent,model,seed,fold):
    folder=parent/model
    cfg=read(folder/"manifest.json")
    base=read(Path("results/pilot")/fold/"seed0/fixed/manifest.json")
    assert cfg==dict(base,model=model,seed=seed,engine_hash=cfg["engine_hash"],tag=TAG)
    assert cfg["engine_hash"]==fingerprint([Path("research/seed_engine.py"),Path("research/compiled_orbit.py")])
    assert cfg["code"]==fingerprint(sorted(Path("debris").glob("*.py")))
    index=read(CLEAN/"index.json")
    assert all(index[k] in FOLDS[fold] for k in cfg["test"])
    assert all(index[k] not in FOLDS[fold] for k in cfg["train"])
    net=Hybrid(model)
    updates=read(folder/"complete.json")["updates"]
    trials=[read(p) for p in folder.glob("train-*.json")]
    if model!="fixed":
        cp=torch.load(folder/"checkpoint.pt",weights_only=True)
        assert len(trials)==cp["cursor"]==len(cfg["train"])*cfg["epochs"]
        assert Counter((r["epoch"],r["key"]) for r in trials)==Counter(
            (i,k) for i in range(cfg["epochs"]) for k in cfg["train"])
        losses=[v for r in trials for v in r["loss"]]
        assert np.isfinite(losses).all() and len(losses)==cp["updates"]==updates
        net.load_state_dict(cp["model"])
    else:
        assert not trials and not updates
    counts=Counter()
    for key in cfg["test"]:
        track=np.load(CLEAN/f"{key}.npy")
        info=prefix(track)
        labels=dict(matches(track,info[0])) if info else {}
        for mode in MODES:
            scores=read(folder/mode/(key+".json"))
            assert set(scores)=={"30","90","180"}
            for h,row in scores.items():
                counts[row["status"]]+=1
                j=labels.get(int(h))
                if j is None:
                    assert row["status"]==("missing" if info else "short_prefix")
                elif row["status"]=="ok":
                    assert abs(row["days"]*86400-track[j,0]+track[info[0],0])<1e-5
                    assert np.isclose(float(net.area(info[1])[0].detach()),row["area"],atol=1e-12,rtol=0)
                    assert np.isclose(np.linalg.norm(row["position_m"]-track[j,1:4])/1000,row["km"])
                else:
                    assert row["status"]=="integration_failed"
    return dict(updates=updates,failed=sum(r["failed"] for r in trials),counts=counts,hash=fingerprint(files(folder)))


def run():
    assert __debug__
    tests=read(Path("results/adjoint-validation.json"))
    assert len(tests)==6 and all(a["gradient_relative"]<1e-5 and a["loss_diff"]<1e-6 for a in tests)
    ROOT.mkdir(exist_ok=True)
    state=ROOT/"progress.json"
    done=[]
    with accelerated():
        for seed in range(5):
            for fold in ORDER:
                parent=ROOT/fold/f"seed{seed}"
                for model in MODELS:
                    key=f"{fold}/seed{seed}/{model}"
                    folder=parent/model
                    receipt=folder/"verified.json"
                    atomic(state,dict(active=key,done=done))
                    if receipt.exists():
                        assert read(receipt)==verify(parent,model,seed,fold)
                        done.append(key)
                        continue
                    if seed==1 and fold=="cosmos1408" and model=="density":
                        ref=Path("results/pilot")/fold/"seed1"
                        deadline=time.monotonic()+1200
                        while not (ref/"density/complete.json").exists() or any(
                                "density" not in read(ref/f"summary-{mode}.json")["metrics"]["30"] for mode in MODES):
                            if time.monotonic()>deadline:
                                raise TimeoutError("Check original seed 1 density run")
                            time.sleep(10)
                    log(f"Starting {key}. Outputs {folder}. Resume via python -m research.seed_sweep.")
                    job(fold,seed,model)
                    result=verify(parent,model,seed,fold)
                    if seed==0 or (seed==1 and fold=="cosmos1408" and model in ("fixed","density")):
                        check=parity(parent,model)
                        atomic(folder/"parity.json",check)
                        if check["weight"]>=1e-5 or check["position_m"]>=100:
                            raise RuntimeError(f"Reference discrepancy {check}")
                    modes={m:report(parent,m)["metrics"]["30"][model] for m in MODES}
                    atomic(receipt,result)
                    done.append(key)
                    atomic(state,dict(active=None,done=done))
                    log(f"Verified {key}. {result['updates']} updates, {result['failed']} arc failures, "
                        f"{result['counts']['integration_failed']} failed endpoints. Both reports saved. "
                        f"Persistence 30d median {modes['persistence'].get('median_km',float('nan')):.2f} km, "
                        f"{modes['persistence']['pairs']} paired.")
    assert len(done)==len(set(done))==100
    for fold in ORDER:
        for mode in MODES:
            aggregate(ROOT/fold,mode)
        log(f"Aggregated {fold} across all five seeds for persistence and observed weather.")
    atomic(ROOT/"complete.json",dict(jobs=done,folds=ORDER,seeds=list(range(5)),models=MODELS))


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Assertions required")
    run()
