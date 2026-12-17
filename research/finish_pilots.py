"""Complete the seed-0 ablations one at a time with durable handoff updates."""
from pathlib import Path
import sys
import subprocess
from collections import Counter
import numpy as np
import torch
from debris.report import report, read
from debris.prepare import CLEAN, atomic
from debris.model import Hybrid
from debris.run import prefix, fingerprint, FOLDS, HORIZONS
from research.catalogue_reference import save_csv

ROOT=Path("results/pilot")
ORDER=("cosmos1408","fengyun","both2009","iridium","cosmos2251")
DEST=Path("results/ablation-seed0")


def log(line):
    print(line,flush=True)
    with Path("TASKS.md").open("a",encoding="utf8") as f:
        f.write("\n- E09 "+line+"\n")


@torch.no_grad()
def verify(fold,model):
    parent=ROOT/fold/"seed0"
    folder=parent/model
    settings=read(folder/"manifest.json")
    fixed=read(parent/"fixed/manifest.json")
    assert settings==dict(fixed,model=model)
    assert settings["code"]==fingerprint(sorted(Path("debris").glob("*.py")))
    idx=read(CLEAN/"index.json")
    assert all(idx[k] in FOLDS[fold] for k in settings["test"])
    assert all(idx[k] not in FOLDS[fold] for k in settings["train"])
    train=[read(p) for p in folder.glob("train-*.json")]
    assert Counter((r["epoch"],r["key"]) for r in train)==Counter(
        (i,k) for i in range(settings["epochs"]) for k in settings["train"])
    cp=torch.load(folder/"checkpoint.pt",weights_only=True)
    assert len(train)==cp["cursor"]
    losses=[loss for r in train for loss in r["loss"]]
    assert np.isfinite(losses).all() and len(losses)==cp["updates"]==read(folder/"complete.json")["updates"]
    net=Hybrid(model).eval()
    net.load_state_dict(cp["model"])
    rows=[]
    counts=Counter()
    for key in settings["test"]:
        track=np.load(CLEAN/f"{key}.npy")
        info=prefix(track)
        area,offset=net.area(info[1]) if info else (None,None)
        for mode in settings["weather"]:
            forecasts=read(folder/mode/f"{key}.json")
            assert set(forecasts)==set(map(str,HORIZONS))
            for h,r in forecasts.items():
                counts[r["status"]]+=1
                if r["status"]=="ok":
                    assert info and np.isclose(r["area"],float(area),rtol=1e-10)
                    t=track[:,0]-track[info[0],0]
                    j=np.argmin(abs(t-int(h)*86400))
                    assert abs(r["days"]-int(h))<=1 and abs(t[j]-86400*r["days"])<1e-6
                    assert np.isclose(np.linalg.norm(r["position_m"]-track[j,1:4])/1000,r["km"])
        rows.append(dict(id=key,area=float(area) if info else None,log_offset=float(offset) if info else None))
    metrics={}
    for mode in settings["weather"]:
        metrics[mode]=report(parent,mode)["metrics"]["30"][model]
    return dict(fold=fold,model=model,updates=len(losses),failed_arcs=sum(r["failed"] for r in train),
                objects=rows,counts=counts,metrics=metrics,weights=fingerprint([folder/"checkpoint.pt"]))


def main():
    if not __debug__:
        raise ValueError("Assertions required")
    DEST.mkdir(exist_ok=True)
    all_rows=[]
    for model in ("encoder","joint"):
        for fold in ORDER:
            out=DEST/f"{model}-{fold}.json"
            stage=fold+"-s0"
            queue=ROOT/f"queue-{model}-{stage}.json"
            key=f"{fold}/seed0/{model}"
            done=queue.exists() and read(queue)["jobs"].get(key,{}).get("status")=="complete"
            if not done:
                cmd=["-m","research.run_grid","--tag","pilot","--folds",fold,"--seeds","0",
                     "--limit","3","--models",model,"--fast","--stage",stage]
                log("Running python "+" ".join(cmd)+". Check "+str(ROOT/key)+" and restart via python -m research.finish_pilots after interruption.")
                with (ROOT/f"{model}-{fold}.log").open("a") as f:
                    subprocess.run([sys.executable,*cmd],stdout=f,stderr=subprocess.STDOUT,check=True)
            assert read(queue)["jobs"][key]["status"]=="complete"
            result=verify(fold,model)
            if out.exists():
                assert read(out)==result
            else:
                atomic(out,result)
                m=result["metrics"]["persistence"]
                log(f"{model} {fold} verified. {result['updates']} updates, {result['failed_arcs']} failed arcs, "
                    f"{result['counts']['integration_failed']} failed endpoints across weather modes. "
                    f"30d persistence {m['pairs']} pairs, median {m.get('median_km',float('nan')):.2f} km. Both reports and {out} saved.")
            all_rows.extend(dict(model=model,fold=fold,**r) for r in result["objects"])
            save_csv(DEST/"pilot-areas.csv",all_rows)
    atomic(DEST/"complete.json",dict(models=2,folds=5,rows=len(all_rows)))


if __name__=="__main__":
    main()
