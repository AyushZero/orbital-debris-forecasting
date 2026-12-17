"""Secondary standalone learner controls specified after H21-date development."""
from unittest.mock import patch
from sklearn.base import clone
import numpy as np
import sys
from threadpoolctl import threadpool_limits
from research import h22_report as report
from research.h22_model import fit,design,adjust,TRAIN,ROOT,SOURCES,Path,read,load,verify,seal,digest,col
from research.h22_history import log

DEST=ROOT/"direct"


def extended_fit():
    models,latest=fit()
    rows=[r for src in SOURCES.values() for g in read(src/"selected.json")["groups"]
          for r in load(TRAIN/(g+".csv")) if int(r["day"])%40==0]
    models["sparse"]=clone(models["full"]).fit(design(rows,"full"),np.log1p(col(rows,"target")))
    seal(DEST/"sparse.json",dict(n=len(rows),days=sorted(set(int(r["day"]) for r in rows))))
    return models,latest


def direct(rows,models,bounded,fixed):
    out={}
    for k,m in models.items():
        x=design(rows,"full" if k=="sparse" else k)
        out[k]=np.clip(np.expm1(m.predict(x)),1,15000)
    boost=adjust(rows,{},bounded,fixed)["shock"]/bounded
    out["reinforced"]=out["full"]*np.sqrt(boost)
    out["floor95"]=np.maximum(.95*fixed,out["full"])
    return out


def main(action):
    DEST.mkdir(exist_ok=True)
    if action=="freeze":
        paths=[Path(__file__),Path(report.__file__),ROOT/"inputs.json",
               ROOT/"scores-development/complete.json",Path("H22_DIRECT.md")]
        seal(DEST/"inputs.json",{p.as_posix():digest(p) for p in paths})
        for name in ("inputs.json","history"):
            # Report code expects the original history and input receipts under its root.
            if name=="inputs.json":
                continue
            (DEST/name).mkdir(exist_ok=True)
            for c in SOURCES:
                for suffix in (".csv",".json"):
                    src=ROOT/name/(c+suffix)
                    dst=DEST/name/src.name
                    if not dst.exists():
                        dst.write_bytes(src.read_bytes())
                    assert digest(dst)==digest(src)
        log("H22d.2 Direct controls frozen before reading shifted metrics.")
        return
    verify(DEST/"inputs.json")
    verify(ROOT/"inputs.json")
    for c in SOURCES:
        for ext in (".csv",".json"):
            assert digest(ROOT/"history"/(c+ext))==digest(DEST/"history"/(c+ext))
    with patch.object(report,"ROOT",DEST),patch.object(report,"adjust",direct),patch.object(report,"fit",extended_fit):
        report.run(action)
    log(f"H22 standalone controls saved for {action}.")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        main(sys.argv[1])
