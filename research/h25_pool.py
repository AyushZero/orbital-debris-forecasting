"""Post hoc, group-independent radius pooling. Do not alter H25 fixed comparisons."""
from unittest.mock import patch
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from research.h25_report import (ROOT,GROUPS,SPLIT,load,read,verify,Path,save_csv,seal,digest,
                                  log,report,col,compare,tables_for_group)
from research.h24_model import POOLS

DEST=ROOT/"pool"


def pooled(h24,phase,joint):
    center=(h24+phase)*.5
    return center+np.clip((joint-center)/3,0,.1*center)


def adjustment(folder):
    params=read(folder/"params.json")
    factors=params["factors"]
    rows=[r for pool in POOLS if (folder/(pool+".csv")).exists() for r in load(folder/(pool+".csv"))]
    x=pooled(col(rows,"enhanced")*factors["h24"],col(rows,"phase")*factors["phase"],
             col(rows,"joint")*factors["joint"])
    groups=np.array([r["group"] for r in rows])
    assert set(groups)==set(params["source"])
    return params["budget"]/np.mean([x[groups==g].mean() for g in sorted(set(groups))])


def main(action):
    DEST.mkdir(exist_ok=True)
    receipt=DEST/"inputs.json"
    if action=="freeze":
        paths=[Path(__file__),Path("H25_FOLLOWUP.md"),ROOT/"model.json",ROOT/"scores-2025/complete.json"]
        seal(receipt,{p.as_posix():digest(p) for p in paths})
        log("H25d.2 Exploratory combination frozen before 2023 scoring.")
        return
    verify(receipt)
    year=int(action)
    dest=DEST/action
    dest.mkdir(exist_ok=True)
    src=ROOT/("scores-"+action)
    verify(src/"complete.json")
    paths=[receipt,src/"complete.json"]
    tables=dict(predictions=[],summary=[],availability=[],windows=[],intervals=[],influence=[],factors=[])
    rows=load(src/"predictions.csv")
    for pool in POOLS:
        folder=ROOT/"fit"/str(year-1)/pool
        verify(folder/"complete.json")
        a=adjustment(folder)
        tables["factors"].append(dict(pool=pool,multiplier=a))
        for g in GROUPS:
            if SPLIT[g]!=pool:
                continue
            batch=[r for r in rows if r["group"]==g]
            x=pooled(*(col(batch,k) for k in ("h24","phase","joint")))
            for r,v in zip(batch,x):
                r.update(pool_raw=v,pool_budget=a*v)
            tables["predictions"].extend(batch)
            n=next(int(r["members"]) for r in load(src/"availability.csv") if r["group"]==g)
            tables_for_group(tables,batch,dict(group=g,pool=pool,fold=pool),n,
                             ("h24","pool_raw","pool_budget"),year==2025)
    report.aggregate(tables)
    for k in ("pool_raw","pool_budget"):
        compare(action,tables["windows"],"h24",k,tables["intervals"],tables["influence"])
    for name,rows in tables.items():
        p=dest/(name+".csv")
        save_csv(p,rows)
        paths.append(p)
    seal(dest/"complete.json",{p.as_posix():digest(p) for p in paths})
    log(f"H25d.3 {year} pooling and budget sensitivity saved.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["freeze"],["2025"],["2023"]):
        raise ValueError("Specify freeze, 2025 or 2023")
    with threadpool_limits(limits=1):
        main(sys.argv[1])
