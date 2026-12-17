"""Resumable H23 fold training and historical feature extraction."""
from unittest.mock import patch
import sys
import joblib
from threadpoolctl import threadpool_limits
from research import h23_model,h22_transfer
from research.h23_split import (ROOT,OLD,source,h12,Path,read,load,digest,seal,verify,save_csv,log)
from research.h22_transfer import timed

STARTS=(24,34,44,49,37,42)
FOLDS=("0","1","2","3","4","external")


def freeze():
    verify(ROOT/"split.json")
    paths=[Path(__file__),ROOT/"split.json",Path("H23_PROTOCOL.md"),
           *[Path("research/"+m+".py") for m in ("h23_model","h23_split","h22_model",
            "h22_history","h22_transfer","h22_audit","rolling_sgp4","sgp4_states")],
           OLD/"scores-shifted/complete.json",OLD/"scores-development/complete.json"]
    seal(ROOT/"inputs.json",{p.as_posix():digest(p) for p in paths})
    log("H23c Protocol, sources, model and policies sealed. Run python -m research.h23 folds then external.")


def fitfold(fold,split):
    dst=ROOT/fold
    dst.mkdir(exist_ok=True)
    receipt=dst/"fit.json"
    if not receipt.exists():
        models,info=h23_model.train(split,fold)
        joblib.dump(models,dst/"models.joblib",compress=3)
        seal(dst/"calibration.json",info)
        seal(receipt,{p.as_posix():digest(p) for p in (dst/"models.joblib",dst/"calibration.json",
                                                       ROOT/"inputs.json")})
        log(f"H23c {fold} fit on {info['n']} pairs. Past width factor {info['factor']:.4f}.")
    verify(receipt)


def features(pool,groups):
    dest=ROOT/"data"
    dest.mkdir(exist_ok=True)
    src=source(pool)
    members=load(src/"members.csv")
    tracks=None
    for g in groups:
        receipt=dest/(g+".json")
        if receipt.exists():
            verify(receipt)
            continue
        if tracks is None:
            with patch.object(h12,"OUT",src):
                tracks=h12.tracks(2025)
        ids=[r["id"] for r in members if r["group"]==g]
        data=[dict(r,start=s) for k in ids for s in STARTS for r in timed(tracks[k],g,k,s,2025)]
        if not data:
            raise ValueError(f"No matches for {g}")
        assert len(data)==len({(r["id"],r["day"]) for r in data})
        path=dest/(g+".csv")
        save_csv(path,data)
        seal(receipt,{path.as_posix():digest(path)})
        log(f"H23 {pool}/{g} cached {len(data)} pairs.")


def score(fold,split):
    dst=ROOT/fold
    verify(dst/"fit.json")
    info=read(dst/"calibration.json")
    models=joblib.load(dst/"models.joblib")
    paths=[dst/"fit.json"]
    for s in split:
        if s["fold"]!=fold:
            continue
        g=s["group"]
        assert g not in info["source"]
        receipt=dst/(g+".json")
        src=ROOT/"data"/(g+".csv")
        verify(src.with_suffix(".json"))
        if not receipt.exists():
            rows=load(src)
            out=h23_model.predict(rows,models,info)
            p=dst/(g+".csv")
            save_csv(p,[dict(group=g,start=r["start"],day=r["day"],id=r["id"],error=r["error"],
                      **{k:v[i] for k,v in out.items()}) for i,r in enumerate(rows)])
            seal(receipt,{v.as_posix():digest(v) for v in (p,src,dst/"fit.json")})
        verify(receipt)
        paths.append(receipt)
    seal(dst/"complete.json",{p.as_posix():digest(p) for p in paths})
    log(f"H23 {fold} predictions and checksums complete.")


def main(action):
    if action=="freeze":
        return freeze()
    verify(ROOT/"inputs.json")
    verify(ROOT/"split.json")
    split=load(ROOT/"split.csv")
    folds=FOLDS[:-1] if action=="folds" else ("external",)
    if action=="external":
        for f in FOLDS[:-1]:
            verify(ROOT/f/"complete.json")
    for f in folds:
        fitfold(f,split)
    for pool in dict.fromkeys(r["pool"] for r in split if r["fold"] in folds):
        features(pool,[r["group"] for r in split if r["pool"]==pool])
    for f in folds:
        score(f,split)


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["freeze"],["folds"],["external"]):
        raise ValueError("Specify freeze, folds or external with assertions enabled")
    with threadpool_limits(limits=1):
        main(sys.argv[1])
