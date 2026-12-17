"""Freeze training, absolute-time exclusions, models and split identities."""
from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
from debris.run import fingerprint
from research.rolling_sgp4 import OUT,DAY,read,load,save_csv,KEYS,FULL,stamp
from research.phase_ml import matrix,CAP

BASE=["base_"+c for c in "xyzuvw"]
TRUTH=["truth_"+c for c in "xyz"]
ARMS={"history":FULL,"enhanced":KEYS,"scale":KEYS}


def splits(rows):
    train=[r for r in rows if r["split"]=="fit"]
    cutoff=max(float(r["epoch"]) for r in train)+5*DAY
    excluded={(r["event"],r["day"]) for r in rows if r["split"]=="cal" and float(r["origin"])<cutoff}
    def tag(r):
        return "excluded" if (r["event"],r["day"]) in excluded else r["split"]
    parts={s:[r for r in rows if tag(r)==s] for s in ("fit","excluded","cal","test")}
    assert min(float(r["origin"]) for r in parts["cal"])>=cutoff
    assert max(float(r["epoch"]) for r in parts["cal"])+5*DAY<=min(float(r["origin"]) for r in parts["test"])
    assert not {r["id"] for r in parts["test"]}&{r["id"] for r in train+parts["cal"]}
    return parts


def main():
    source=OUT/"features.csv"
    assert read(OUT/"prepared.json")["hash"]==fingerprint([source,OUT/"coverage.csv"])
    parts=splits(load(source))
    cfg=dict(hash=fingerprint([source,Path(__file__),Path("research/rolling_sgp4.py"),Path("research/phase_ml.py")]),
             counts={k:len(v) for k,v in parts.items()})
    stamp(OUT/"fit.json",cfg)
    save_csv(OUT/"split.csv",[dict(event=r["event"],id=r["id"],day=r["day"],origin=r["origin"],
                                epoch=r["epoch"],use=s) for s,rows in parts.items() for r in rows])
    print(cfg)
    rows=parts["fit"]
    phase=np.clip(matrix(rows,["target"]).ravel(),-CAP,CAP)
    error=np.linalg.norm(matrix(rows,BASE)[:,:3]-matrix(rows,TRUTH),axis=1)
    for name,keys in ARMS.items():
        dest=OUT/(name+".joblib")
        if not dest.exists():
            opts=dict(loss="quantile",quantile=.9) if name=="scale" else dict(loss="absolute_error")
            model=HistGradientBoostingRegressor(**opts,max_iter=80,learning_rate=.05,max_leaf_nodes=7,
                min_samples_leaf=40,l2_regularization=1.,early_stopping=False,random_state=42)
            with threadpool_limits(limits=1):
                model.fit(matrix(rows,keys),np.log1p(error) if name=="scale" else phase)
            tmp=dest.with_suffix(".tmp")
            joblib.dump(dict(model=model,keys=keys,hash=cfg["hash"]),tmp)
            tmp.replace(dest)
            with Path("TASKS.md").open("a",encoding="utf8") as f:
                f.write(f"\n- H03 {name} fit saved at {dest} using {len(rows)} rows.\n")
        assert joblib.load(dest)["hash"]==cfg["hash"]
    stamp(OUT/"fitted.json",dict(hash=fingerprint([OUT/(m+".joblib") for m in ARMS]+[OUT/"split.csv",OUT/"fit.json"])))


if __name__=="__main__":
    main()
