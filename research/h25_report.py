"""Fixed split and paired comparisons of all H25 variants."""
from unittest.mock import patch
from collections import defaultdict
import sys
import numpy as np
import joblib
from threadpoolctl import threadpool_limits
from research import h23_report as report
from research.h25_model import (ROOT,OLD,H23,Path,load,read,verify,digest,seal,save_csv,log,
                                col,GROUPS,data,apply,SPLIT,broad)
from research.h25_audit import predictions,key
from research.h24_stats import compare
from research.h24_data import STARTS


def bundle(year,g):
    pool=SPLIT[g]
    folder=ROOT/"fit"/str(year)/pool
    verify(folder/"complete.json")
    old=None
    if year==2024:
        path=H23/"broad/external"/pool
        verify(path/"fit.json")
        assert g not in read(path/"sources.json")["groups"]
        old=joblib.load(path/"model.joblib")
    return joblib.load(folder/"trees.joblib"),read(folder/"params.json"),old


def score(rows,models):
    trees,params,old=models
    z=broad.radius(old,broad.design(rows,"full")) if old is not None else None
    return apply(rows,trees,params,z)


def tables_for_group(tables,rows,meta,n,methods,extra=True):
    with patch.object(report,"STARTS",STARTS[:4]+STARTS[6:] if extra else STARTS[:4]):
        report.score(rows,meta,methods,tables,n)
    if extra:
        second=dict(windows=[],summary=[],availability=[])
        with patch.object(report,"STARTS",STARTS[4:6]):
            report.score(rows,meta,methods,second,n)
        for name,b in second.items():
            if name=="summary":
                b=[dict(r,scope="extra" if r["scope"]=="primary" else "extra_late") for r in b]
            tables[name].extend(b)


def report_year(year):
    verify(ROOT/"model.json")
    verify(ROOT/"inputs.json")
    dest=ROOT/("scores-"+str(year))
    dest.mkdir(exist_ok=True)
    paths=[Path(__file__),Path(report.__file__),ROOT/"model.json"]
    tables=dict(predictions=[],windows=[],summary=[],availability=[],intervals=[],influence=[],groups=[],minimum10=[])
    ref=predictions(year)
    members={r["group"]:int(r["members"]) for r in load(H23/"split.csv")}
    for g in GROUPS:
        rows=data(year,g)
        out=score(rows,bundle(year-1,g))
        paths.extend([ROOT/"fit"/str(year-1)/SPLIT[g]/"complete.json",ROOT/str(year)/(g+".json")])
        batch=[]
        for i,r in enumerate(rows):
            v=ref.pop(key(r))
            for m in (("h24","blend") if year==2025 else ("h24",)):
                np.testing.assert_allclose(out[m][i],float(v["scaled" if m=="h24" else m]),rtol=1e-10)
            assert float(r["error"])==float(v["error"])
            batch.append(dict(group=g,id=r["id"],start=r["start"],day=r["day"],error=r["error"],
                        **{k:x[i] for k,x in out.items()}))
        tables["predictions"].extend(batch)
        tables_for_group(tables,batch,dict(group=g,pool=SPLIT[g],fold=SPLIT[g]),members[g],tuple(out),year==2025)
    assert not ref
    report.aggregate(tables)
    for m in out:
        if m!="h24":
            compare(str(year),tables["windows"],"h24",m,tables["intervals"],tables["influence"])
        for g in GROUPS:
            b=[r for r in tables["summary"] if r["method"]==m and r["group"]==g and r["scope"]=="primary"]
            tables["groups"].append(dict(group=g,method=m,**report.summarize(b)))
        rates=defaultdict(list)
        for r in tables["windows"]:
            if r["method"]==m and r["start"] in STARTS[:4] and r["n"]>=10:
                rates[r["group"],r["start"]].append(r["coverage"])
        minima=[min(v) for v in rates.values()]
        tables["minimum10"].append(dict(method=m,schedules=len(minima),windows=sum(map(len,rates.values())),
                                       minimum=np.mean(minima),worst=min(minima)))
    for m in (["uniform","blend_budget"] if year==2025 else ["uniform"]):
        compare(str(year),tables["windows"],m,"joint",tables["intervals"],tables["influence"])
    for name,b in tables.items():
        p=dest/(name+".csv")
        save_csv(p,b)
        paths.append(p)
    seal(dest/"complete.json",{p.as_posix():digest(p) for p in paths})
    log(f"H25d {year} replayed H24 on {len(tables['predictions'])} rows. Paired comparisons saved.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["2025"],["2023"]):
        raise ValueError("Specify 2025 or 2023 with assertions")
    with threadpool_limits(limits=1):
        report_year(int(sys.argv[1]))
