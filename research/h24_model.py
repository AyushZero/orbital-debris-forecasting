"""Train launch-disjoint eccentric specialists, with calibration in 2024 only."""
import sys
import numpy as np
import joblib
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
from research.h24_data import (ROOT,OLD,Path,read,load,verify,digest,seal,save_csv,log,
                              GROUPS,source,DAY,h12)
from research.h22_model import design,col

POOLS=("H12","H13","H14","H15")
MODES=("plain","history","enhanced")
EXTRA=[f"{key}{lag}" for lag in (7,14,30) for key in ("n","med","q","bias")]
EXTRA+=["disagreement","upper","updates","gap","period"]


def freeze():
    verify(ROOT/"meteor.json")
    verify(OLD/"complete.json")
    paths=[Path(__file__),Path("H24_PROTOCOL.md"),ROOT/"meteor.json",ROOT/"audit.json",
            OLD/"complete.json",OLD/"split.json",*[Path("research/"+s+".py") for s in
            ("h24_audit","h24_data","h22_transfer","h22_model","h22_history","rolling_sgp4")]]
    paths.extend(source(c)/str(y)/"elements.csv" for c in POOLS for y in (2024,2025))
    seal(ROOT/"inputs.json",{p.as_posix():digest(p) for p in paths})
    log("H24c Frozen protocol and feature/model sources. Run h24_data 2024, h24_model train, h24_data 2025.")


def matrix(rows,mode):
    if mode=="plain":
        return design(rows,"full")
    hist=np.column_stack([col(rows,k) for k in EXTRA])
    if mode=="history":
        return hist
    if mode=="enhanced":
        return np.column_stack([design(rows,"full"),hist])
    raise ValueError(mode)


def fit(rows,mode):
    m=HistGradientBoostingRegressor(loss="quantile",quantile=.9,learning_rate=.06,max_iter=140,
            max_leaf_nodes=15,min_samples_leaf=35,l2_regularization=1.,early_stopping=False,random_state=42)
    return m.fit(matrix(rows,mode),np.log1p(col(rows,"error")))


def radius(rows,model,mode):
    return np.clip(np.expm1(model.predict(matrix(rows,mode))),1,50000)


def scale(rows):
    groups=sorted({r["group"] for r in rows})
    scores=col(rows,"ratio")
    group=np.array([r["group"] for r in rows])
    w=np.zeros(len(rows))
    for g in groups:
        w[group==g]=1/np.sum(group==g)
    order=np.argsort(scores)
    ix=np.searchsorted(np.cumsum(w[order]),.9*sum(w))
    return float(np.clip(scores[order[ix]],.75,1.5))


def train():
    verify(ROOT/"inputs.json")
    split={r["group"]:r["pool"] for r in load(OLD/"split.csv") if r["group"] in GROUPS}
    sources={}
    for g in GROUPS:
        verify(ROOT/"2024"/(g+".json"))
        sources[g]=load(ROOT/"2024"/(g+".csv"))
    for pool in POOLS:
        dest=ROOT/pool
        dest.mkdir(exist_ok=True)
        receipt=dest/"fit.json"
        if receipt.exists():
            verify(receipt)
            continue
        groups=[g for g in GROUPS if split[g]!=pool]
        rows=[r for g in groups for r in sources[g]]
        assert max(col(rows,"epoch"))<h12.utc(2025)-5*DAY
        cal=[]
        for inner in POOLS:
            if inner==pool:
                continue
            early=[r for r in rows if split[r["group"]]!=inner and int(r["day"])<=225]
            val=[r for r in rows if split[r["group"]]==inner and int(r["day"])>=265]
            assert {r["id"] for r in early}.isdisjoint(r["id"] for r in val)
            last=max(col(early,"epoch"))
            assert min(col(val,"origin"))-last>=5*DAY
            pred=radius(val,fit(early,"enhanced"),"enhanced")
            cal.extend(dict(inner=inner,group=r["group"],id=r["id"],day=r["day"],last=last,
                        origin=r["origin"],ratio=float(r["error"])/x) for x,r in zip(pred,val))
        save_csv(dest/"validation.csv",cal)
        info=dict(source_groups=groups,n=len(rows),latest=max(col(rows,"epoch")),scale=scale(cal))
        seal(dest/"train.json",info)
        joblib.dump({mode:fit(rows,mode) for mode in MODES},dest/"trees.joblib",compress=3)
        paths=[dest/"validation.csv",dest/"train.json",dest/"trees.joblib",ROOT/"inputs.json",
               *[ROOT/"2024"/(g+".csv") for g in groups]]
        seal(receipt,{p.as_posix():digest(p) for p in paths})
        log(f"H24d {pool} excluded, {len(rows)} source rows, 2024-only factor {info['scale']:.4f}.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["freeze"],["train"]):
        raise ValueError("Use freeze or train with assertions")
    with threadpool_limits(limits=1):
        freeze() if sys.argv[1]=="freeze" else train()
