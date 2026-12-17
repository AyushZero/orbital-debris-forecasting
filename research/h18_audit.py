"""Paired object resampling conditional on the fitted models and observed dates."""
import numpy as np
import matplotlib.pyplot as plt
from research.h18 import ROOT, read, load, col, verify, save_csv, h17, OLD, FIXED, train, design, base
from research import h16_model
from research.h14_followup import feedback
from threadpoolctl import threadpool_limits
from unittest.mock import patch


def audit():
    verify(ROOT/"complete.json")
    verify(ROOT/"protocol.json")
    rng = np.random.default_rng(42)
    fitted, _ = train()
    constant = read(FIXED)["constant"]
    by_group, omission, draws = [], [], []
    for start in (50,*h17.SCHEDULES):
        directory = ROOT/str(start)
        verify(directory/"complete.json")
        rows = load(directory/"predictions.csv")
        groups = sorted({r["group"] for r in rows})
        days = sorted({int(r["day"]) for r in rows})
        for group in groups:
            batch = [r for r in rows if r["group"]==group]
            if start==50:
                prior = h16_model.observations(group,2024)
                with patch.object(h16_model,"ROOT",ROOT):
                    query = h16_model.observations(group,2025)
                assert [(r["id"],r["day"]) for r in query]==[(r["id"],r["day"]) for r in batch]
                def quantiles(data):
                    return np.clip(np.expm1(fitted.predict(design(data))),1,15000)
                q = base.multipliers(base.coords(prior),col(prior,"sgp4")/quantiles(prior),base.coords(query))
                scaled = feedback(query,quantiles(query)*q)*constant
                np.testing.assert_allclose(scaled,col(batch,"scaled"),rtol=1e-12)
            error = col(batch,"error")
            def loss(name):
                d = error-col(batch,name)
                return np.maximum(.9*d,-.1*d)
            delta = loss("blend")-loss("fixed")
            np.testing.assert_allclose(delta,col(batch,"change"))
            _, idx = np.unique([r["id"] for r in batch],return_inverse=True)
            sums = np.bincount(idx,weights=delta)
            counts = np.bincount(idx)
            samples = rng.integers(0,len(sums),(5000,len(sums)))
            boot = sums[samples].sum(1)/counts[samples].sum(1)
            if start==50:
                draws.append(boot)
            lo,hi = np.quantile(boot,[.025,.975])
            by_group.append(dict(start=start,group=group,ids=len(sums),change=delta.mean(),lo=lo,hi=hi))
        for day in days:
            changes = [np.mean([float(r["change"]) for r in rows if r["group"]==g and int(r["day"])!=day])
                       for g in groups]
            omission.append(dict(start=start,omitted=day,change=np.mean(changes)))
    save_csv(ROOT/"paired.csv",by_group)
    save_csv(ROOT/"omit-date.csv",omission)
    primary = [r for r in by_group if r["start"]==50]
    print("Primary mean interval",np.quantile(np.mean(draws,axis=0),[.025,.975]))
    print("IDs",sum(r["ids"] for r in primary))
    for start in (50,*h17.SCHEDULES):
        changes = [r["change"] for r in by_group if r["start"]==start]
        values = [r["change"] for r in omission if r["start"]==start]
        print(start, "lower loss",sum(x<0 for x in changes),"mean",np.mean(changes),"omit",min(values),max(values))
    fig,(left,right) = plt.subplots(1,2,figsize=(11,4.8),layout="constrained")
    for i,r in enumerate(primary):
        left.plot([r["lo"],r["hi"]],[i,i],color="#577386")
        left.scatter(r["change"],i,color="#096b65",s=28)
    left.axvline(0,color="#ad4b32",ls="--")
    left.set_yticks(range(len(primary)),[r["group"] for r in primary])
    left.invert_yaxis()
    left.set(title="Primary schedule by launch",xlabel="Blend minus fixed loss (km), 95% intervals")
    summary = load(ROOT/"macro.csv")
    for i,scope in enumerate(("primary","development")):
        for name,color in (("fixed","#8b4026"),("blend","#006963"),("direct","#465680")):
            r = next(r for r in summary if r["scope"]==scope and r["method"]==name)
            x,y = float(r["loss"]),100*float(r["gap"])
            right.scatter(x,y,marker=["o","^"][i],s=48,color=color)
            right.annotate(name,(x,y),xytext=(5,3),textcoords="offset points",color=color)
    right.set(title="Circles show primary, triangles development",xlabel="90th percentile loss (km)",
              ylabel="Mean absolute coverage gap (percentage points)",xlim=(75,148),ylim=(2,8.2))
    for ax in (left,right):
        ax.spines[["top","right"]].set_visible(False)
    for ext in ("png","svg"):
        fig.savefig(ROOT/("comparison."+ext),dpi=180)


if __name__=="__main__":
    with threadpool_limits(limits=1):
        audit()
