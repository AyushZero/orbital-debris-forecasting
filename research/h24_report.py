"""Evaluate models on exactly the same H23 rows with preassigned schedules."""
from unittest.mock import patch
import numpy as np
from threadpoolctl import threadpool_limits
from research import h23_report as report
from research.h24_model import (ROOT,OLD,Path,load,read,verify,digest,seal,save_csv,log,
                              GROUPS,joblib,radius,MODES,DAY,col)
from research.h22_audit import key
from research.h24_data import STARTS

METHODS=("full","broad","average","support","plain","history","enhanced","scaled","blend")
SCOPES={"primary":STARTS[:4],"extra":STARTS[4:6],"diagnostic":STARTS[6:]}


def evaluate(rows,info,models):
    assert min(col(rows,"origin"))-info["latest"]>=5*DAY
    assert {r["group"] for r in rows}.isdisjoint(info["source_groups"])
    x={mode:radius(rows,models[mode],mode) for mode in MODES}
    x["scaled"]=x["enhanced"]*info["scale"]
    return x


def main():
    verify(ROOT/"inputs.json")
    dest=ROOT/"scores"
    dest.mkdir(exist_ok=True)
    files=[Path(__file__),Path(report.__file__),ROOT/"inputs.json",OLD/"broad/external/complete.json"]
    verify(files[-1])
    prior={key(r):r for r in load(OLD/"broad/external/predictions.csv") if r["group"] in GROUPS}
    split={s["group"]:s for s in load(OLD/"split.csv")}
    tables=dict(summary=[],availability=[],predictions=[],windows=[])
    for g in GROUPS:
        s=split[g]
        src=ROOT/s["pool"]
        for path in (src/"fit.json",ROOT/"2025"/(g+".json"),OLD/"stress/external"/(g+".json")):
            verify(path)
            files.append(path)
        rows=load(ROOT/"2025"/(g+".csv"))
        info=read(src/"train.json")
        models=joblib.load(src/"trees.joblib")
        preds=evaluate(rows,info,models)
        hold=load(OLD/"stress/external"/(g+".csv"))
        extra={key(r):r for r in hold}
        # H23 stress stored the average, not the raw broader tree. Recompute it.
        from research.h23_stress import models as frozen
        from research.h23_model import radius as old_radius,design
        bundle=frozen(s)
        broad=old_radius(bundle[2],design(rows,"full"))
        preds["blend"]=np.sqrt(broad*preds["scaled"])
        batch=[]
        for i,r in enumerate(rows):
            ref=(extra if int(r["start"]) in SCOPES["extra"] else prior).pop(key(r))
            assert abs(float(ref["error"])-float(r["error"]))<1e-7
            np.testing.assert_allclose(float(ref["average"]),np.sqrt(broad[i]*float(ref["full"])),rtol=1e-11)
            batch.append(dict(group=g,id=r["id"],day=r["day"],start=r["start"],error=r["error"],
                  full=ref["full"],average=ref["average"],support=ref["support"],broad=broad[i],
                  **{k:v[i] for k,v in preds.items()}))
        assert not extra
        tables["predictions"].extend(batch)
        meta=dict(group=g,pool=s["pool"],fold=s["pool"])
        with patch.object(report,"STARTS",STARTS[:4]+STARTS[6:]):
            report.score(batch,meta,METHODS,tables,int(s["members"]))
        separate=dict(summary=[],availability=[],windows=[])
        with patch.object(report,"STARTS",SCOPES["extra"]):
            report.score(batch,meta,METHODS,separate,int(s["members"]))
        for name,data in separate.items():
            if name=="summary":
                data=[dict(r,scope="extra" if r["scope"]=="primary" else "extra_late") for r in data]
            tables[name].extend(data)
        log(f"H24d {g} verified {len(batch)} matched rows and H23 average.")
    assert not prior
    report.aggregate(tables)
    for name,data in tables.items():
        p=dest/(name+".csv")
        save_csv(p,data)
        files.append(p)
    seal(dest/"complete.json",{p.as_posix():digest(p) for p in files})
    log("H24d Scores, ablations and omissions sealed.")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        main()
