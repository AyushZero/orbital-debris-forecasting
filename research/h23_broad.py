"""Post hoc 2024 augmentation. Never train on the panel being predicted."""
import sys
from unittest.mock import patch
import numpy as np
import joblib
from threadpoolctl import threadpool_limits
from research.h23_split import ROOT,EXTERNAL,TRAIN,source,Path,verify,read,load,seal,digest,save_csv,log,h12
from research.h23_report import aggregate,score,key,col
from research.h23_model import fit,radius,design
from research.h22_history import extract
from research.h23_half import HALF

DEST=ROOT/"broad"


def supplement(pool,split):
    folder=DEST/"train"
    folder.mkdir(exist_ok=True)
    src=source(pool)
    with patch.object(h12,"OUT",src):
        tracks=h12.tracks(2024)
    for s in split:
        if s["pool"]!=pool:
            continue
        g=s["group"]
        path=folder/(g+".csv")
        receipt=path.with_suffix(".json")
        if not receipt.exists():
            raw=src/"2024"/(g+".csv")
            assert digest(raw)==read(raw.with_name(g+"-scores.json"))["table"]
            rows=[r for r in load(raw) if r["status"]=="ok"]
            ids={r["id"] for r in load(src/"members.csv") if r["group"]==g}
            assert {r["id"] for r in rows}<=ids
            history={key(r):r for r in extract(rows,tracks)}
            keys="ecc perigee altitude inclination bstar median_b drift_b mad_b age epoch".split()
            data=[dict(history.pop((g,r["id"],int(r["day"]))),target=r["sgp4"],
                       **{k:r[k] for k in keys}) for r in rows]
            assert not history
            save_csv(path,data)
            seal(receipt,{p.as_posix():digest(p) for p in [raw,path,src/"2024/elements.csv"]})
        verify(receipt)
    log(f"H23 broad {pool} historical features complete.")


def augment(rows,x,half,z):
    eccentric=col(rows,"ecc")>.1
    protect=np.clip(z,x,2*x)
    return dict(full=x,broad=z,average=np.sqrt(x*z),support=np.where(eccentric,protect,half),
                mixed=np.where(eccentric,protect,np.sqrt(half*z)))


def run(panel,split):
    dest=DEST/panel
    dest.mkdir(exist_ok=True)
    verify(HALF/panel/"complete.json")
    paths=[DEST/"inputs.json",HALF/panel/"complete.json"]
    tables=dict(summary=[],windows=[],availability=[],predictions=[])
    values={key(r):float(r["half"]) for r in load(HALF/panel/"predictions.csv")}
    external=panel=="external"
    field="pool" if external else "fold"
    for f in (EXTERNAL if external else ("0","1","2","3","4")):
        held=[s for s in split if s[field]==f]
        src=[s for s in split if s[field]!=f]
        assert set(r["launch"] for r in held).isdisjoint(r["launch"] for r in src)
        folder=dest/f
        folder.mkdir(exist_ok=True)
        receipt=folder/"fit.json"
        files=[]
        for s in src:
            p=(DEST/"train" if s["pool"] in EXTERNAL else TRAIN)/(s["group"]+".csv")
            verify(p.with_suffix(".json"))
            files.append(p)
        if not receipt.exists():
            rows=[r for p in files for r in load(p)]
            seal(folder/"sources.json",dict(groups=[r["group"] for r in src],n=len(rows),
                 latest=max(col(rows,"epoch")),eccentric=int(sum(col(rows,"ecc")>.1))))
            model=fit(rows)
            joblib.dump(model,folder/"model.joblib",compress=3)
            seal(receipt,{p.as_posix():digest(p) for p in [*files,folder/"sources.json",folder/"model.joblib"]})
            log(f"H23 broad fit excluding {f}, {len(rows)} rows.")
        verify(receipt)
        paths.append(receipt)
        model=joblib.load(folder/"model.joblib")
        for s in held:
            g=s["group"]
            verify(ROOT/s["fold"]/(g+".json"))
            rows=load(ROOT/s["fold"]/(g+".csv"))
            feat=load(ROOT/"data"/(g+".csv"))
            assert list(map(key,rows))==list(map(key,feat))
            assert min(col(feat,"origin"))>read(folder/"sources.json")["latest"]+5*86400
            half=np.array([values.pop(key(r)) for r in rows])
            out=augment(feat,col(rows,"full"),half,radius(model,design(feat,"full")))
            for i,r in enumerate(rows):
                pred={k:v[i] for k,v in out.items()}
                r.update(pred)
                tables["predictions"].append(dict(group=g,id=r["id"],day=r["day"],error=r["error"],
                    start=r["start"],ecc=feat[i]["ecc"],**pred))
            score(rows,dict(group=g,pool=s["pool"],fold=f),tuple(out),tables,int(s["members"]))
    assert not values
    aggregate(tables)
    for name,table in tables.items():
        p=dest/(name+".csv")
        save_csv(p,table)
        paths.append(p)
    seal(dest/"complete.json",{p.as_posix():digest(p) for p in paths})
    log(f"H23 broad {panel} report sealed.")


def main(action):
    DEST.mkdir(exist_ok=True)
    verify(ROOT/"inputs.json")
    verify(ROOT/"split.json")
    split=load(ROOT/"split.csv")
    if action=="freeze":
        paths=[Path(__file__),Path("H23_BROAD.md"),ROOT/"inputs.json",ROOT/"checks/complete.json",
               *[source(c)/"2024/elements.csv" for c in EXTERNAL],
               *[HALF/p/"complete.json" for p in ("folds","external")]]
        seal(DEST/"inputs.json",{p.as_posix():digest(p) for p in paths})
        log("H23d.8 Sealed exploratory augmentation before broad model fitting.")
        return
    verify(DEST/"inputs.json")
    if action=="prepare":
        for pool in EXTERNAL:
            supplement(pool,split)
    else:
        run(action,split)


if __name__=="__main__":
    if not __debug__ or len(sys.argv)!=2 or sys.argv[1] not in ("freeze","prepare","folds","external"):
        raise ValueError("Specify freeze, prepare, folds or external with assertions")
    with threadpool_limits(limits=1):
        main(sys.argv[1])
