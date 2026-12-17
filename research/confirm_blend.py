"""Frozen equal-weight rank fusion and log-scale pooling."""
import sys
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
from threadpoolctl import threadpool_limits
from research.confirm_eval import (ROOT,OLD,DAYS,load,digest,seal,save,setup,run,read,
                                   threshold,col,matrix,measure,log)

RULES=("blend",)
DEST=ROOT/"dmsp13"/"blend"


def sources():
    return [Path(__file__),Path("BSTAR_PLAN.md"),ROOT/"primary.json",DEST/"factor.json"]


def apply(rows):
    rank=(rankdata(-col(rows,"abs_bstar"))+rankdata(-col(rows,"frozen")))/2
    for r,x in zip(rows,rank):
        r["blend"]=-float(x)
    for i,r in enumerate(sorted(rows,key=lambda r:(-r["blend"],r["id"])),1):
        r["blend_rank"]=i


def calibrate(context):
    _,_,_,simple,cal=context
    bykey={(r["event"],r["day"],r["id"]):r for r in load(OLD/"features.csv") if r["split"]=="cal"}
    cf=[bykey[r["event"],r["day"],r["id"]] for r in cal]
    b=simple["bstar"]
    bs=np.maximum(1.,np.expm1(b["model"].predict(abs(matrix(cf,["bstar"])))))
    y=col(cal,"sgp4")
    x=col(cal,"scale")
    f=threshold(y/x)
    np.testing.assert_allclose(threshold(y/bs),b["factor"])
    factor=threshold(y/np.sqrt(x*bs))
    seal(DEST/"factor.json",dict(n=len(cal),enhanced=f,bstar=b["factor"],blend=factor,
         code=digest(Path(__file__)),protocol=digest(Path("BSTAR_PLAN.md"))))
    return factor/np.sqrt(f*b["factor"])


def main():
    assert digest(ROOT/"primary.csv")==read(ROOT/"primary.json")["hash"]
    DEST.mkdir(exist_ok=True)
    ctx=setup()
    adjustment=calibrate(ctx)
    run("dmsp13",ctx,sys.modules[__name__])
    rows=load(ROOT/"dmsp13/evaluation/predictions.csv")
    output=[]
    for r in rows:
        x=float(r["sgp4_frozen"])
        b=float(r["radius_bstar"])
        output.append(dict(day=r["day"],id=r["id"],sgp4=float(r["sgp4"]),enhanced=x,bstar=b,
                           blend=adjustment*np.sqrt(x*b)))
    save(DEST/"radii.csv",output)
    summary=[]
    for day in [*DAYS,"pooled"]:
        selected=[r for r in output if day=="pooled" or int(r["day"])==day]
        for m in ("enhanced","bstar","blend"):
            summary.append(dict(day=day,model=m,**measure(col(selected,"sgp4"),col(selected,m))))
    save(DEST/"summary.csv",summary)
    seal(DEST/"complete.json",{k:digest(DEST/k) for k in ("factor.json","radii.csv","summary.csv")})
    log("H08b blended radii and review ranks saved. Check research.confirm_check reserved.")


if __name__=="__main__":
    with threadpool_limits(limits=1):
        main()
