"""Train direct quantile radii and compare on staggered 2025 schedules."""
from pathlib import Path
from shutil import copyfile
from unittest.mock import patch
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
from research import h13_geometry, h14_geometry as base, h15_model, h16_model, h17
from research.h17 import OLD, load, read, seal, digest, verify, save_csv, col, log, metrics, replay, h12
from research.h14_followup import feedback

ROOT = Path("results/h18-v1")
DATES = list(range(50,331,40))
FIXED = Path("results/h17-transfer-v1/freeze.json")


def design(rows):
    cols = [col(rows,k) for k in ("inclination","consensus","scatter","smooth","has_hind",
                                   "hindcast","hind_error","smooth_missing","consensus_missing")]
    proxy = np.log(np.abs(col(rows,"bstar"))+1e-9)-col(rows,"perigee")/65
    return np.column_stack([base.features(rows,True),*cols,np.abs(cols[1]),np.abs(cols[3]),proxy])


def train():
    rows, sources = [], {}
    for module in (h13_geometry,base,h15_model):
        for group in read(module.ROOT/"selected.json")["groups"]:
            rows.extend(module.observations(group,2024))
            path = module.ROOT/"2024"/(group+".csv")
            sources[path.as_posix()] = digest(path)
    assert {r["id"] for r in rows}.isdisjoint(r["id"] for r in load(OLD/"members.csv"))
    model = HistGradientBoostingRegressor(loss="quantile",quantile=.9,max_iter=160,learning_rate=.05,
            max_leaf_nodes=15,min_samples_leaf=50,l2_regularization=1.,early_stopping=False,random_state=42)
    model.fit(design(rows),np.log1p(col(rows,"sgp4")))
    latest = float(max(col(rows,"epoch")))
    seal(ROOT/"training.json",dict(n=len(rows),latest=latest,sources=sources))
    return model, latest


def evaluate(start, dates, source, model, latest, constant):
    folder = ROOT/str(start)
    folder.mkdir(exist_ok=True)
    if (folder/"complete.json").exists():
        verify(folder/"complete.json")
        return
    summary, detail, windows = [], [], []
    def radius(rows):
        return np.clip(np.expm1(model.predict(design(rows))),1,15000)
    for group in read(OLD/"selected.json")["groups"]:
        past = h16_model.observations(group,2024)
        with patch.object(h16_model,"ROOT",source):
            rows = [r for r in h16_model.observations(group,2025) if int(r["day"]) in dates]
        assert min(col(rows,"origin"))-max(latest,max(col(past,"epoch")))>=5*86400
        baseline = feedback(rows,h15_model.original_radius(past,rows))*constant
        if source==h17.ROOT:
            ref = [r for r in load(source/str(start)/"predictions.csv") if r["launch"]==group]
            np.testing.assert_allclose(baseline,col(ref,"constant"),rtol=0,atol=0)
        scale = base.multipliers(base.coords(past),col(past,"sgp4")/radius(past),base.coords(rows))
        direct = feedback(rows,radius(rows)*scale)
        methods = dict(fixed=baseline,direct=direct,scaled=direct*constant,
                       blend=np.sqrt(baseline*direct*constant))
        y, days = col(rows,"sgp4"),col(rows,"day")
        for name,x in methods.items():
            assert np.isfinite(x).all() and (x>0).all()
            by_day = []
            for d in np.unique(days):
                mask = days==d
                by_day.append(dict(group=group,method=name,day=int(d),**metrics(y[mask],x[mask])))
            windows.extend(by_day)
            stats = metrics(y,x)
            summary.append(dict(group=group,method=name,**stats,gap=abs(stats["coverage"]-.9),
                                minimum=min(r["coverage"] for r in by_day)))
        def loss(x):
            return np.maximum(.9*(y-x),.1*(x-y))
        change = loss(methods["blend"])-loss(baseline)
        detail.extend(dict(group=group,id=r["id"],day=r["day"],error=y[i],change=change[i],
                           **{m:x[i] for m,x in methods.items()}) for i,r in enumerate(rows))
    for name, data in (("summary",summary),("windows",windows),("predictions",detail)):
        save_csv(folder/(name+".csv"),data)
    seal(folder/"complete.json",{p.as_posix():digest(p) for p in folder.glob("*.csv")})
    log(f"H18 schedule {start} saved, {len(detail)} pairs.")


def main():
    ROOT.mkdir(exist_ok=True)
    verify(h17.ROOT/"protocol.json")
    verify(h17.ROOT/"complete.json")
    verify(OLD/"protocol.json")
    h16_model.verify_freeze()
    paths = [Path(__file__),Path("H18_PROTOCOL.md"),Path(h17.__file__),FIXED,OLD/"freeze.json"]
    for rel in ["members.csv","selected.json","inventory.csv","2025/extract.json"]+[
            f"2024/{g}-calibration.json" for g in read(OLD/"selected.json")["groups"]]:
        dst = ROOT/rel
        dst.parent.mkdir(parents=True,exist_ok=True)
        copyfile(OLD/rel,dst)
        paths.append(dst)
    seal(ROOT/"protocol.json",{p.as_posix():digest(p) for p in paths})
    model, latest = train()
    log("H18 direct learner fitted. Scoring day 50 schedule using cached H16 tracks.")
    with patch.object(h17,"ROOT",ROOT), patch.object(h17,"DAYS",DATES):
        h17.score()
    with patch.object(h16_model,"ROOT",ROOT), patch.object(h12,"OUT",OLD):
        rows = [r for g in read(OLD/"selected.json")["groups"] for r in h16_model.observations(g,2025)]
        save_csv(ROOT/"replay.csv",[replay(2025,rows,h12.tracks(2025))])
    constant = read(FIXED)["constant"]
    evaluate(50,DATES,ROOT,model,latest,constant)
    for start, dates in h17.SCHEDULES.items():
        evaluate(start,dates,h17.ROOT,model,latest,constant)
    macro = []
    for scope,starts in (("primary",[50]),("development",list(h17.SCHEDULES))):
        table = [r for start in starts for r in load(ROOT/str(start)/"summary.csv")]
        for method in ("fixed","direct","scaled","blend"):
            subset = [r for r in table if r["method"]==method]
            macro.append(dict(scope=scope,method=method,**{k:col(subset,k).mean()
                         for k in ("loss","coverage","gap","median_km","minimum","mean_excess")}))
    save_csv(ROOT/"macro.csv",macro)
    files = [ROOT/"macro.csv",ROOT/"training.json",ROOT/"protocol.json",ROOT/"replay.csv",
             *ROOT.glob("*/complete.json")]
    seal(ROOT/"complete.json",{p.as_posix():digest(p) for p in files})


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        main()
