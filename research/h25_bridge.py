"""Retrospective 2023 to 2024 sensitivity. No new predictor or parameter tuning."""
from unittest.mock import patch
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from research import h24_archive as archive
from research.h24_data import TRAIN
from research.h25_model import ROOT,OLD,H23,Path,verify,read,load,digest,seal,save_csv,log
from research.h25_model import predict,train,apply,calibrate,col,SPLIT,GROUPS,DAY,prior
from research.h25_features import enrich,h12,raw
from research.h25_report import tables_for_group,report,compare
from research.h25_pool import pooled,adjustment
from research.h12_report import replay

DEST=ROOT/"bridge"


def prepare(year):
    dest=DEST/str(year)
    dest.mkdir(exist_ok=True)
    for g in GROUPS:
        receipt=dest/(g+".json")
        if receipt.exists():
            verify(receipt)
            continue
        src=raw(year,g)
        ids=[r["id"] for r in load(src/"members.csv") if r["group"]==g]
        with patch.object(h12,"OUT",src):
            tracks=h12.tracks(year)
        rows=[]
        if year==2023:
            # Reuse the prefix constructor with the dense calendar for the earlier year.
            for starts in (TRAIN[:4],TRAIN[4:]):
                with patch.object(archive,"STARTS",starts):
                    rows.extend(r for k in ids for r in archive.rows_for(tracks[k],g,k,year) if r["day"]<=325)
        else:
            rows=[r for k in ids for r in archive.rows_for(tracks[k],g,k,year)]
        assert len(rows)==len({(r["id"],r["day"]) for r in rows})
        assert len({r["day"] for r in rows})==(59 if year==2023 else 32)
        enrich(rows,tracks)
        check=replay(year,[dict(r,sgp4=r["error"]) for r in rows],tracks)
        save_csv(dest/(g+".csv"),rows)
        seal(dest/(g+"-replay.json"),check)
        seal(receipt,{p.as_posix():digest(p) for p in [dest/(g+".csv"),dest/(g+"-replay.json"),
                   src/str(year)/"elements.csv",src/"members.csv"]})
        log(f"H25 bridge {year} {g} {len(rows)} pairs generated and replayed.")


def run():
    paths=[DEST/"inputs.json"]
    for year in (2023,2024):
        for g in GROUPS:
            p=DEST/str(year)/(g+".json")
            verify(p)
            paths.append(p)
    tables=dict(predictions=[],summary=[],windows=[],availability=[],intervals=[],influence=[],groups=[])
    for pool in prior.POOLS:
        folder=DEST/pool
        folder.mkdir(exist_ok=True)
        receipt=folder/"complete.json"
        fitgroups=[g for g in GROUPS if SPLIT[g]!=pool]
        held=[g for g in GROUPS if SPLIT[g]==pool]
        if not receipt.exists():
            rows=[r for g in fitgroups for r in load(DEST/"2023"/(g+".csv"))]
            val=[]
            for inner in prior.POOLS:
                if inner==pool:
                    continue
                early=[r for r in rows if SPLIT[r["group"]]!=inner and int(r["day"])<=225]
                q=[r for r in rows if SPLIT[r["group"]]==inner and int(r["day"])>=265]
                last=max(col(early,"epoch"))
                assert min(col(q,"origin"))-last>=5*DAY
                assert {r["id"] for r in q}.isdisjoint(r["id"] for r in early)
                x=predict(q,train(early))
                b=[dict(group=r["group"],day=r["day"],id=r["id"],error=r["error"],
                    origin=r["origin"],last=last,**{k:v[i] for k,v in x.items()}) for i,r in enumerate(q)]
                save_csv(folder/(inner+".csv"),b)
                val.extend(b)
            params=dict(year=2023,source=fitgroups,held=held,n=len(rows),latest=max(col(rows,"epoch")),**calibrate(val))
            seal(folder/"params.json",params)
            scalar=adjustment(folder)
            tests=[r for g in held for r in load(DEST/"2024"/(g+".csv"))]
            assert {r["id"] for r in rows}.isdisjoint(r["id"] for r in tests)
            out=apply(tests,train(rows),params)
            out["pool_raw"]=pooled(out["h24"],out["phase"],out["joint"])
            out["pool_budget"]=out["pool_raw"]*scalar
            save_csv(folder/"predictions.csv",[dict(group=r["group"],id=r["id"],start=r["start"],
                 day=r["day"],error=r["error"],**{k:v[i] for k,v in out.items()}) for i,r in enumerate(tests)])
            seal(receipt,{p.as_posix():digest(p) for p in [folder/"params.json",*folder.glob("*.csv"),*paths]})
            log(f"H25 bridge {pool} calibration and held predictions saved.")
        verify(receipt)
        paths.append(receipt)
        batch=load(folder/"predictions.csv")
        tables["predictions"].extend(batch)
        methods=[k for k in batch[0] if k not in ("group","id","start","day","error")]
        for g in held:
            n=next(int(r["members"]) for r in load(H23/"split.csv") if r["group"]==g)
            tables_for_group(tables,[r for r in batch if r["group"]==g],dict(pool=pool,group=g,fold=pool),n,methods,False)
    report.aggregate(tables)
    for m in methods:
        if m!="h24":
            compare("2024",tables["windows"],"h24",m,tables["intervals"],tables["influence"])
        for g in GROUPS:
            b=[r for r in tables["summary"] if r["method"]==m and r["group"]==g and r["scope"]=="primary"]
            tables["groups"].append(dict(group=g,method=m,**report.summarize(b)))
    for name,b in tables.items():
        p=DEST/(name+".csv")
        save_csv(p,b)
        paths.append(p)
    seal(DEST/"complete.json",{p.as_posix():digest(p) for p in paths})
    log("H25 bridge 2024 sensitivity sealed, models unchanged.")


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2 or sys.argv[1] not in ("freeze","2023","2024","score"):
        raise ValueError("Specify freeze, 2023, 2024 or score")
    with threadpool_limits(limits=1):
        action=sys.argv[1]
        if action=="freeze":
            DEST.mkdir(exist_ok=True)
            files=[Path(__file__),ROOT/"pool/inputs.json",ROOT/"model.json",ROOT/"inputs.json",
                   Path("research/h24_archive.py"),Path("research/h25_report.py")]
            seal(DEST/"inputs.json",{p.as_posix():digest(p) for p in files})
            log("H25 bridge locked for chronological 2023–24 check, no changes to pooling rules.")
        else:
            for p in (DEST/"inputs.json",ROOT/"model.json",ROOT/"inputs.json",ROOT/"pool/inputs.json"):
                verify(p)
            run() if action=="score" else prepare(int(action))
