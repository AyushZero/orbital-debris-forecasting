"""Compare the frozen H22 learner and ablations on identical H21 rows."""
from unittest.mock import patch
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from research import h21_report as report,h21,h21_gate
from research.h21_diagnostics import stress
from research.h22_audit import ROOT,INITIAL,SHIFT,DIAG,SOURCES,Path,read,load,col,digest,verify,seal,key,h12
from research.h22_model import fit,adjust,TRAIN
from research.h22 import TEST,DATES,log

SCOPES=dict(full=lambda d:d>0,away=lambda d:(abs(d-122)>10)&(abs(d-317)>10),
            late=lambda d:d>280,outside=lambda d:abs(d-260)>20)


def evaluate(rows,year,weather,models,latest,meta,tables):
    assert min(col(rows,"origin"))>latest+5*86400
    assert all(abs(h12.utc(year)+int(r["day"])*86400-float(r["origin"])-float(r["age"])*86400)<.01 for r in rows)
    def radii(batch,yr,w):
        old,scales=stress(batch,yr,w)
        methods={k:old[k] for k in ("fixed","bounded","stress")}
        methods.update(adjust(batch,models,old["bounded"],old["fixed"]))
        return methods,{d:{} for d in scales}
    with patch.object(report,"radii",radii),patch.object(report,"SCOPES",SCOPES):
        report.evaluate(rows,year,weather,meta,tables)


def joined(rows,history,obs):
    batch=[]
    for r in rows:
        k=key(r)
        h,t=history[k],obs[k]
        assert h["origin"]==t["origin"] and float(t["sgp4"])==float(r["error"])
        batch.append({**t,**h,**r})
    return batch


def run(action):
    assert action in ("development","shifted")
    dest=ROOT/("scores-"+action)
    dest.mkdir(exist_ok=True)
    verify(ROOT/"inputs.json")
    if (dest/"complete.json").exists():
        verify(dest/"complete.json")
        return
    dev=action=="development"
    sets=[(INITIAL,h21.DATES),(SHIFT,h21_gate.DATES)] if dev else [(TEST,DATES)]
    weather=read(h12.CLEAN/"weather.json")
    models,latest=fit()
    paths=[ROOT/"inputs.json",Path(__file__),*TRAIN.glob("*.json")]
    tables=dict(predictions=[],summary=[],windows=[],availability=[])
    for c,src in SOURCES.items():
        f=(ROOT if dev else TEST)/"history"/c
        verify(f.with_suffix(".json"))
        paths.append(f.with_suffix(".json"))
        history={key(r):r for r in load(f.with_suffix(".csv"))}
        seen=set()
        for base,schedules in sets:
            folder=base/c
            for receipt in (folder/"complete.json",folder/"protocol.json"):
                verify(receipt)
                paths.append(receipt)
            obs={}
            for g in read(src/"selected.json")["groups"]:
                raw=load(folder/"2025"/(g+".csv"))
                for r in raw:
                    if r["status"]=="ok":
                        obs[g,r["id"],int(r["day"])]=r
                for status in sorted({r["status"] for r in raw}):
                    tables["availability"].append(dict(cohort=c,group=g,source=base.name,status=status,
                            n=sum(r["status"]==status for r in raw)))
            for s in schedules:
                sub=folder/str(s)
                verify(sub/"complete.json")
                paths.append(sub/"complete.json")
                rows=joined(load(sub/"predictions.csv"),history,obs)
                for g in sorted({r["group"] for r in rows}):
                    batch=[r for r in rows if r["group"]==g]
                    assert not seen.intersection(map(key,batch))
                    seen.update(map(key,batch))
                    evaluate(batch,2025,weather,models,latest,dict(cohort=c,start=s,group=g),tables)
        assert seen==set(history)
    if dev:
        verify(DIAG/"complete.json")
        paths.append(DIAG/"complete.json")
        orig={key(r):r for r in load(DIAG/"predictions.csv")}
        for r in tables["predictions"]:
            assert float(orig[key(r)]["bounded"])==r["bounded"]
    report.finish(dest,tables,paths)
    log(f"H22d {action} {len(tables['predictions'])} comparisons and ablations sealed.")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        run(sys.argv[1])
