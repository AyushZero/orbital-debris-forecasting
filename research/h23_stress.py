"""Final fixed historical sensitivity check and reusable H23 held models."""
import sys
from unittest.mock import patch
import joblib
import numpy as np
from threadpoolctl import threadpool_limits
from research import h23_report as report,h23_model
from research.h23 import ROOT,Path,load,read,digest,verify,seal,save_csv,source,h12,timed,log
from research.h23_broad import DEST as BROAD,augment
from research.h23_followup import taper,signals
from research.h18 import col

DEST=ROOT/"stress"
EXTRA=(28,38)


def models(s):
    f=s["fold"]
    a=ROOT/f
    b=BROAD/("external" if f=="external" else "folds")/(s["pool"] if f=="external" else f)
    verify(a/"fit.json")
    verify(b/"fit.json")
    info=read(a/"calibration.json")
    extra=read(b/"sources.json")
    assert s["group"] not in info["source"] and s["group"] not in extra["groups"]
    return joblib.load(a/"models.joblib"),info,joblib.load(b/"model.joblib"),extra["latest"]


def combine(x,half,z,ecc,revision,delta):
    proposed=np.where(ecc>.1,np.sqrt(x*z),half)
    return np.where((revision>.25)&(delta>.25),np.maximum(proposed,x),proposed)


def predict(rows,bundle):
    tree,info,other,latest=bundle
    assert min(col(rows,"origin"))>latest+5*86400
    result=h23_model.predict(rows,tree,info)
    x=result["full"]
    rev,delta=signals(rows)["revision"],col(rows,"delta7")
    half=(result["pool"]+taper(result["pool"],rev,delta))/2
    z=h23_model.radius(other,h23_model.design(rows,"full"))
    out=augment(rows,x,half,z)
    del out["broad"],out["mixed"]
    out["compromise"]=combine(x,half,z,col(rows,"ecc"),rev,delta)
    return out


def generate(s,tracks,bundle):
    g=s["group"]
    members=load(source(s["pool"])/"members.csv")
    ids=[m["id"] for m in members if m["group"]==g]
    rows=[dict(r,start=start) for k in ids for start in EXTRA for r in timed(tracks[k],g,k,start,2025)]
    assert len(rows)==len(set(map(report.key,rows))) and rows
    out=predict(rows,bundle)
    return [dict(group=g,id=r["id"],day=r["day"],start=r["start"],error=r["error"],
                 **{k:v[i] for k,v in out.items()}) for i,r in enumerate(rows)]


def run(panel):
    dest=DEST/panel
    dest.mkdir(exist_ok=True)
    paths=[DEST/"inputs.json",BROAD/panel/"complete.json"]
    verify(paths[0])
    verify(paths[1])
    tables=dict(summary=[],windows=[],availability=[])
    secondary=dict(summary=[],windows=[],availability=[])
    split=[s for s in load(ROOT/"split.csv") if (s["fold"]=="external")==(panel=="external")]
    cache={}
    last=None
    for s in split:
        g=s["group"]
        p=dest/(g+".csv")
        receipt=p.with_suffix(".json")
        if not receipt.exists():
            if last!=s["pool"]:
                with patch.object(h12,"OUT",source(s["pool"])):
                    tracks=h12.tracks(2025)
                last=s["pool"]
            f=s["pool"] if panel=="external" else s["fold"]
            if f not in cache:
                cache[f]=models(s)
            save_csv(p,generate(s,tracks,cache[f]))
            seal(receipt,{p.as_posix():digest(p)})
            log(f"H23 extra starts saved for {g}.")
        verify(receipt)
        paths.append(receipt)
        meta=dict(group=g,pool=s["pool"],fold=s["fold"])
        methods=("full","average","support","compromise")
        with patch.object(report,"STARTS",EXTRA):
            report.score(load(p),meta,methods,secondary,int(s["members"]))
        verify(ROOT/s["fold"]/(g+".json"))
        rows=load(ROOT/s["fold"]/(g+".csv"))
        feat=load(ROOT/"data"/(g+".csv"))
        assert list(map(report.key,rows))==list(map(report.key,feat))
        f=s["pool"] if panel=="external" else s["fold"]
        if f not in cache:
            cache[f]=models(s)
        out=predict(feat,cache[f])
        np.testing.assert_allclose(out["full"],col(rows,"full"),rtol=1e-12)
        for i,r in enumerate(rows):
            r.update({k:v[i] for k,v in out.items()})
        report.score(rows,meta,methods,tables,int(s["members"]))
    for name,items in secondary.items():
        for r in items:
            if "scope" in r:
                r["scope"]="extra_"+r["scope"]
        tables[name].extend(items)
    report.aggregate(tables)
    for name,data in tables.items():
        path=dest/(name+".csv")
        save_csv(path,data)
        paths.append(path)
    seal(dest/"complete.json",{p.as_posix():digest(p) for p in paths})
    log(f"H23 {panel} extra schedules scored.")


def main(action):
    verify(ROOT/"inputs.json")
    verify(ROOT/"split.json")
    DEST.mkdir(exist_ok=True)
    if action=="freeze":
        paths=[Path(__file__),Path("H23_STRESS.md"),ROOT/"inputs.json",BROAD/"inputs.json",
               Path("research/h23_followup.py"),Path(report.__file__),
               *[BROAD/p/"complete.json" for p in ("folds","external")]]
        seal(DEST/"inputs.json",{p.as_posix():digest(p) for p in paths})
        log("H23e.2 Extra date comparison frozen. No subsequent tuning.")
    else:
        run(action)


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["freeze"],["folds"],["external"]):
        raise ValueError("Use freeze, folds or external")
    with threadpool_limits(limits=1):
        main(sys.argv[1])
