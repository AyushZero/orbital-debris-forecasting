"""Post hoc combination of H17 peak protection and H20 floors."""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from research import h17, h19
from research.h20_report import (ROOT, read, load, digest, seal, save_csv, verify, variants,
                                 col, metrics, h12, h16_model)

DEST = ROOT/"exploratory"


def extensions(blend, fixed, solar, peak):
    baseline = variants(blend,fixed,solar)
    return dict(fixed=fixed,floor=baseline["floor"],protected=baseline["protected"],
                solar95=baseline["floor95"]*solar,
                peak85=baseline["protected"]*peak,peak95=baseline["floor95"]*solar*peak)


def main():
    verify(ROOT/"complete.json")
    DEST.mkdir(exist_ok=True)
    weather = read(h12.CLEAN/"weather.json")
    old = h19.ROOT/"guard"
    receipt = read(old/"complete.json")["tables"]
    results, windows, factors = [], [], []
    for cohort,starts in (("H20",(20,40)),("H19",(30,40,50,25,35,45))):
        for start in starts:
            if cohort=="H20":
                path = ROOT/f"predictions-{start}.csv"
            else:
                path = old/f"{start}.csv"
                assert digest(path)==receipt[path.name]
            rows = load(path)
            scales = {}
            for day in sorted({int(r["day"]) for r in rows}):
                boundary = int(h12.utc(2025)/86400)+day
                solar = h16_model.factors(day,[],weather)["solar"]
                ratio, peak = h17.peak_factor(weather,boundary)
                scales[day] = solar,peak
                factors.append(dict(cohort=cohort,start=start,day=day,solar=solar,ratio=ratio,peak=peak))
            detail = []
            for group in sorted({r["group"] for r in rows}):
                batch = [r for r in rows if r["group"]==group]
                y,days = col(batch,"error"),col(batch,"day")
                solar,peak = np.array([scales[d] for d in days]).T
                methods = extensions(col(batch,"blend"),col(batch,"fixed"),solar,peak)
                np.testing.assert_allclose(methods["floor"],col(batch,"floor"))
                if cohort=="H20":
                    np.testing.assert_allclose(methods["protected"],col(batch,"protected"))
                for i,r in enumerate(batch):
                    detail.append(dict(group=group,id=r["id"],day=r["day"],error=y[i],
                                       **{m:x[i] for m,x in methods.items()}))
                for method,x in methods.items():
                    key = dict(cohort=cohort,start=start,group=group,method=method)
                    local = []
                    for day in np.unique(days):
                        mask = days==day
                        local.append(dict(**key,day=int(day),**metrics(y[mask],x[mask])))
                    windows.extend(local)
                    for scope,keep in (("all",days>0),("outside",abs(days-260)>20)):
                        stats = metrics(y[keep],x[keep])
                        subset = [r for r in local if scope=="all" or abs(r["day"]-260)>20]
                        results.append(dict(**key,scope=scope,**stats,gap=abs(stats["coverage"]-.9),
                                            minimum=min(r["coverage"] for r in subset),windows=len(subset),
                                            low=sum(r["coverage"]<.8 for r in subset)))
            save_csv(DEST/f"{cohort}-{start}.csv",detail)
    macro = []
    for cohort in ("H20","H19"):
        for scope in ("all","outside"):
            for method in methods:
                subset = [r for r in results if r["cohort"]==cohort and r["scope"]==scope and r["method"]==method]
                keys = ("loss","coverage","gap","minimum","median_km","mean_excess")
                macro.append(dict(cohort=cohort,scope=scope,method=method,
                                  **{k:np.mean([r[k] for r in subset]) for k in keys},
                                  worst=min(r["minimum"] for r in subset),low=sum(r["low"] for r in subset),
                                  windows=sum(r["windows"] for r in subset)))
    for name,table in (("summary",results),("windows",windows),("factors",factors),("macro",macro)):
        save_csv(DEST/(name+".csv"),table)
    seal(DEST/"complete.json",dict(script=digest(Path(__file__)),primary=digest(ROOT/"complete.json"),
         tables={p.name:digest(p) for p in DEST.glob("*.csv")}))
    plot(windows)


def plot(windows):
    fig,axes = plt.subplots(1,2,figsize=(11,4.5),layout="constrained",sharey=True)
    for ax,start in zip(axes,(20,40)):
        days = list(range(start,start+320,40))
        for name,label,color,marker in (("fixed","Fixed","#526579","o"),("floor","85% floor","#ae4b24","s"),
                                        ("protected","Floor + solar","#007772","^"),
                                        ("peak85","Plus peak (exploratory)","#693f93","x")):
            values = [100*np.mean([r["coverage"] for r in windows if r["cohort"]=="H20"
                                  and r["start"]==start and r["method"]==name and r["day"]==d]) for d in days]
            ax.plot(days,values,label=label,color=color,marker=marker,alpha=.85)
        ax.axhline(90,ls=":",color="gray")
        ax.set(xticks=days,ylim=(25,102),xlabel="Days after January 1, 2025",title=f"Schedule starting on day {start}")
        ax.spines[["top","right"]].set_visible(False)
        ax.grid(axis="y",alpha=.15)
    axes[0].set_ylabel("Mean coverage across launches (%)")
    axes[1].legend(frameon=False,loc="lower right",fontsize=8)
    for ext in ("png","svg"):
        fig.savefig(ROOT/("coverage."+ext),dpi=180)


if __name__=="__main__":
    main()
