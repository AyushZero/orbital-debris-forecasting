"""Exploratory residual fit on H14/H15 calibration records, with H16 local scaling."""
from pathlib import Path
from unittest.mock import patch
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
from research import h14_geometry as base, h15_model, h16_model
from research.h14_followup import feedback
from research.h17 import (ROOT, OLD, SCHEDULES, read, seal, digest, verify, load, save_csv,
                          col, h12, peak_factor, metrics)

DEST = ROOT/"learned"


def design(rows, weather):
    history = []
    for origin in col(rows,"origin"):
        day = int(origin//86400)
        recent = np.array([weather[str(t)][:2] for t in range(day-28,day)])
        f, ap = recent.T
        history.append([f.std()/f.mean(), f[-7:].mean()/f.mean(), ap[-7:].mean(),
                        ap.max(), f[-1]/f.mean()])
    return np.column_stack([base.features(rows,True), history])


def fit(weather):
    rows = []
    sources = {}
    for module in (base,h15_model):
        for g in read(module.ROOT/"selected.json")["groups"]:
            rows.extend(module.observations(g,2024))
            path = module.ROOT/"2024"/(g+".csv")
            sources[path.as_posix()] = digest(path)
    assert {r["id"] for r in rows}.isdisjoint(r["id"] for r in load(OLD/"members.csv"))
    x = design(rows,weather)
    y = np.log((1+col(rows,"sgp4"))/base.radii(rows)["bstar_ml"])
    model = HistGradientBoostingRegressor(loss="absolute_error",max_iter=80,learning_rate=.05,
        max_leaf_nodes=7,min_samples_leaf=40,l2_regularization=1.,early_stopping=False,random_state=42)
    model.fit(x,y)
    center = float(np.median(model.predict(x)))
    latest = float(max(col(rows,"epoch")))
    seal(DEST/"fit.json",dict(n=len(rows),center=center,latest=latest,inputs=sources,
                              code=digest(Path(__file__)),protocol=digest(ROOT/"protocol.json")))

    def radius(batch):
        offset = model.predict(design(batch,weather))-center
        return base.radii(batch)["bstar_ml"]*np.clip(np.exp(offset),.5,2)
    return radius,latest


def main():
    verify(ROOT/"protocol.json")
    verify(ROOT/"complete.json")
    DEST.mkdir(exist_ok=True)
    weather = read(h12.CLEAN/"weather.json")
    radius, latest = fit(weather)
    constant = np.exp(np.mean(np.log(col(load(OLD/"adjustments.csv"),"joint"))))
    summaries, diagnostic = [], []
    for group in read(OLD/"selected.json")["groups"]:
        past = h16_model.observations(group,2024)
        ref = h16_model.observations(group,2025)
        with patch.object(h16_model,"ROOT",ROOT):
            shifted = h16_model.observations(group,2025)
        ratios = col(past,"sgp4")/radius(past)
        detail = []
        for start,dates in {20:list(range(20,301,40)),**SCHEDULES}.items():
            rows = ref if start==20 else [r for r in shifted if int(r["day"]) in dates]
            assert min(col(rows,"origin"))-max(latest,max(col(past,"epoch"))) >= 5*86400
            y,days = col(rows,"sgp4"),col(rows,"day")
            raw = radius(rows)*base.multipliers(base.coords(past),ratios,base.coords(rows))
            learned = feedback(rows,raw)*constant
            path = OLD/f"{group}-predictions.csv" if start==20 else ROOT/str(start)/"predictions.csv"
            table = [r for r in load(path) if r.get("launch",group)==group]
            assert [(r["id"],r["day"]) for r in rows]==[(r["id"],r["day"]) for r in table]
            np.testing.assert_allclose(y,col(table,"error"))
            joint = col(table,"joint")
            if start==20:
                ratio,factor = peak_factor(weather,int(h12.utc(2025)/86400)+260)
                mask = days==260
                for name,x in dict(joint=joint,peak=joint*factor,learned=learned).items():
                    diagnostic.append(dict(group=group,method=name,factor=factor if name=="peak" else "",
                                           **metrics(y[mask],x[mask])))
            for i,row in enumerate(rows):
                detail.append(dict(start=start,id=row["id"],day=row["day"],error=y[i],learned=learned[i]))
            for scope,mask in (("all",days>0),("outside",abs(days-260)>20)):
                stats = metrics(y[mask],learned[mask])
                minimum = min(np.mean(y[days==d]<=learned[days==d]) for d in np.unique(days[mask]))
                summaries.append(dict(start=start,group=group,scope=scope,minimum=minimum,
                                      gap=abs(stats["coverage"]-.9),**stats))
        save_csv(DEST/(group+".csv"),detail)
    save_csv(DEST/"day260.csv",diagnostic)
    save_csv(DEST/"summary.csv",summaries)
    macro = []
    for start in ["shifted",20,*SCHEDULES]:
        for scope in ("all","outside"):
            selected = [r for r in summaries if r["scope"]==scope and
                        (r["start"] in SCHEDULES if start=="shifted" else r["start"]==start)]
            macro.append(dict(start=start,scope=scope,**{k:np.mean([r[k] for r in selected])
                    for k in ("coverage","gap","loss","median_km","minimum","mean_excess")}))
    save_csv(DEST/"macro.csv",macro)
    seal(DEST/"complete.json",{p.as_posix():digest(p) for p in [DEST/"fit.json",*DEST.glob("*.csv")]})


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        main()
