"""Apply pre-fitted held-launch models on the H22 calendar without retraining."""
from unittest.mock import patch
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from research import h17_transfer,h22_transfer,h23_report as report
from research.h23_stress import (ROOT,BROAD,DEST as STRESS,Path,load,read,digest,verify,
                                seal,save_csv,source,h12,timed,models,predict,log)
from research.h23_model import predict as original

DEST=ROOT/"transfer"


def main(action):
    DEST.mkdir(exist_ok=True)
    rehearsal=action=="rehearse"
    year=2025 if rehearsal else 2026
    src=source("H16") if rehearsal else h17_transfer.DEST
    paths=[Path(__file__),ROOT/"inputs.json",STRESS/"inputs.json",BROAD/"folds/complete.json",
           h22_transfer.DEST/"inputs.json",ROOT/"report-folds/complete.json"]
    for p in paths[1:]:
        verify(p)
    starts=(37,42) if rehearsal else (20,37,42)
    if rehearsal:
        expected={report.key(r):r for r in load(BROAD/"folds/predictions.csv")
                  if int(r["start"]) in starts and r["group"] in read(src/"selected.json")["groups"]}
    else:
        verify(DEST/"inputs.json")
        verify(src/"complete.json")
        expected={}
        paths=[DEST/"inputs.json",src/"complete.json",src/"2026/elements.csv"]
        for name in ("run","supplement"):
            folder=h22_transfer.DEST/name
            verify(folder/"complete.json")
            paths.append(folder/"complete.json")
            expected.update({report.key(r):r for r in load(folder/"predictions.csv")})
    with patch.object(h12,"OUT",src):
        tracks=h12.tracks(year)
    members=load(src/"members.csv")
    split=[s for s in load(ROOT/"split.csv") if s["pool"]=="H16"]
    assert {s["group"] for s in split}==set(read(src/"selected.json")["groups"])
    tables=dict(summary=[],windows=[],availability=[],predictions=[])
    for s in split:
        g=s["group"]
        ids=[r["id"] for r in members if r["group"]==g]
        rows=[dict(r,start=start) for k in ids for start in starts for r in timed(tracks[k],g,k,start,year)]
        if not rows:
            raise ValueError(f"Missing all rows for {g}")
        bundle=models(s)
        out=predict(rows,bundle)
        out["pool"]=original(rows,*bundle[:2])["pool"]
        pred=[]
        for i,r in enumerate(rows):
            ref=expected.pop(report.key(r))
            np.testing.assert_allclose(float(ref["error"]),r["error"],atol=1e-8,rtol=1e-11)
            if rehearsal:
                for k in ("full","average","support"):
                    np.testing.assert_allclose(out[k][i],float(ref[k]),rtol=1e-12)
            pred.append(dict(group=g,id=r["id"],day=r["day"],start=r["start"],error=r["error"],
                             **{k:x[i] for k,x in out.items()}))
        tables["predictions"].extend(pred)
        with patch.object(report,"STARTS",(20,-1,-2,-3,37,42)):
            report.score(pred,dict(group=g,pool="H16",fold=s["fold"]),tuple(out),tables,len(ids))
    assert not expected
    if rehearsal:
        seal(DEST/"inputs.json",{p.as_posix():digest(p) for p in paths})
        log(f"H23 transfer matched {len(tables['predictions'])} H16 historical rows.")
        return
    tables["availability"]=[r for r in tables["availability"] if r["start"] in starts]
    report.aggregate(tables)
    for name,data in tables.items():
        path=DEST/(name+".csv")
        save_csv(path,data)
        paths.append(path)
    seal(DEST/"complete.json",{p.as_posix():digest(p) for p in paths})
    log("H23 2026 held-launch transfer saved. Inspect missingness before interpreting.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["rehearse"],["run"]):
        raise ValueError("Use rehearse or run with assertions")
    with threadpool_limits(limits=1):
        main(sys.argv[1])
