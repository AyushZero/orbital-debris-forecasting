"""Compare jointly calibrated controls without moving later data into earlier fits."""
from unittest.mock import patch
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from research import h23_report as report
from research.h24_archive import DEST
from research.h24_model import (ROOT,OLD,POOLS,GROUPS,Path,load,verify,seal,save_csv,digest,log,
                                DAY,col,scale,fit,radius,h12,read,source)
from research.h24_data import STARTS
from research.h24_stats import compare
from research.h12_report import replay
from research.h22_audit import key

MODES=("plain","enhanced")


def calibrate(rows,split,held,mode):
    validation=[]
    for inner in POOLS:
        if inner==held:
            continue
        train=[r for r in rows if split[r["group"]]!=inner and int(r["day"])<=225]
        test=[r for r in rows if split[r["group"]]==inner and int(r["day"])>=265]
        assert {r["id"] for r in train}.isdisjoint(r["id"] for r in test)
        latest=max(col(train,"epoch"))
        assert latest+5*DAY<=min(col(test,"origin"))
        pred=radius(test,fit(train,mode),mode)
        validation.extend(dict(group=r["group"],id=r["id"],day=r["day"],origin=r["origin"],
                         latest=latest,ratio=float(r["error"])/x) for r,x in zip(test,pred))
    return scale(validation),validation


def main(year):
    verify(DEST/"inputs.json")
    verify(ROOT/"inputs.json")
    origin=DEST if year==2023 else ROOT
    folder=DEST/("scores-"+str(year))
    folder.mkdir(exist_ok=True)
    paths=[Path(__file__),DEST/"inputs.json",ROOT/"inputs.json"]
    if (folder/"complete.json").exists():
        verify(folder/"complete.json")
        return
    split={s["group"]:s["pool"] for s in load(OLD/"split.csv") if s["group"] in GROUPS}
    tables=dict(predictions=[],windows=[],summary=[],availability=[],replay=[],intervals=[],influence=[])
    train,test={},{}
    for y,data in ((year-1,train),(year,test)):
        for g in GROUPS:
            p=origin/str(y)/(g+".csv")
            verify(p.with_suffix(".json"))
            paths.append(p)
            data[g]=load(p)
            if y==year:
                data[g]=[r for r in data[g] if int(r["start"]) in STARTS[:4]]
        for pool in (POOLS if year==2025 else ("all",)):
            with patch.object(h12,"OUT",source(pool) if year==2025 else DEST):
                tracks=h12.tracks(y)
            for g in GROUPS:
                if pool=="all" or split[g]==pool:
                    rows=[dict(r,sgp4=r["error"]) for r in data[g]]
                    tables["replay"].append(dict(group=g,**replay(y,rows,tracks)))
    if year==2025:
        original={key(r):r for r in load(ROOT/"scores/predictions.csv") if int(r["start"]) in STARTS[:4]}
    for pool in POOLS:
        eligible=[g for g in GROUPS if split[g]!=pool]
        rows=[r for g in eligible for r in train[g]]
        held=[g for g in GROUPS if split[g]==pool]
        testrows=[r for g in held for r in test[g]]
        assert {r["id"] for r in rows}.isdisjoint(r["id"] for r in testrows)
        assert max(col(rows,"epoch"))+5*DAY<=min(col(testrows,"origin"))
        sub=folder/pool
        sub.mkdir(exist_ok=True)
        receipt=sub/"complete.json"
        if not receipt.exists():
            preds={}
            factors={}
            for mode in MODES:
                factor,ledger=calibrate(rows,split,pool,mode)
                factors[mode]=factor
                save_csv(sub/(mode+".csv"),ledger)
                preds[mode]=radius(testrows,fit(rows,mode),mode)
                preds["cal_"+mode]=factor*preds[mode]
            save_csv(sub/"predictions.csv",[dict(group=r["group"],start=r["start"],day=r["day"],
                  id=r["id"],error=r["error"],**{k:x[i] for k,x in preds.items()}) for i,r in enumerate(testrows)])
            seal(sub/"sources.json",dict(source=eligible,held=held,n=len(rows),factors=factors))
            seal(receipt,{p.as_posix():digest(p) for p in [*paths,*sub.glob("*.csv"),sub/"sources.json"]})
            log(f"H24f {year} paired calibration {pool} saved.")
        verify(receipt)
        paths.append(receipt)
        batch=load(sub/"predictions.csv")
        if year==2025:
            for r in batch:
                old=original.pop(key(r))
                for k in ("plain","enhanced","cal_enhanced"):
                    np.testing.assert_allclose(float(r[k]),float(old["scaled" if k=="cal_enhanced" else k]),rtol=1e-11)
        tables["predictions"].extend(batch)
        for g in held:
            members=next(int(s["members"]) for s in load(OLD/"split.csv") if s["group"]==g)
            with patch.object(report,"STARTS",STARTS[:4]):
                report.score([r for r in batch if r["group"]==g],dict(group=g,pool=pool,fold=pool),
                         ("plain","enhanced","cal_plain","cal_enhanced"),tables,members)
    if year==2025:
        assert not original
    report.aggregate(tables)
    for a,b in [("plain","enhanced"),("cal_plain","cal_enhanced"),("enhanced","cal_enhanced")]:
        compare(str(year),tables["windows"],a,b,tables["intervals"],tables["influence"])
    for name,rows in tables.items():
        path=folder/(name+".csv")
        save_csv(path,rows)
        paths.append(path)
    seal(folder/"complete.json",{p.as_posix():digest(p) for p in paths})
    log(f"H24f {year} historical replication and resampling complete.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["2023"],["2025"]):
        raise ValueError("Specify 2023 or 2025 with assertions")
    with threadpool_limits(limits=1):
        main(int(sys.argv[1]))
