"""S20 recovery, historical forecast and day-30 comparison."""
from pathlib import Path
import numpy as np
from research.s20_fit import ROOT, METHODS, o, seal
from research.s20_score import REFERENCE

OUT = ROOT/"report"


def bootstrap(labels):
    rng = np.random.default_rng(2020)
    groups = [np.flatnonzero(labels==c) for c in sorted(set(labels))]
    return np.hstack([rng.choice(ix,(10000,len(ix))) for ix in groups])


def decision(points,upper):
    checks = dict(negative_upper=bool(upper<0))
    for panel,b in (("collision","coupled"),("full","coupled"),("full","s13")):
        for key in ("median","mean","p90","failed"):
            if key=="median" and panel=="collision":
                continue
            checks[f"{panel}_{b}_{key}"] = bool(points[panel,"selected"][key]<=points[panel,b][key])
    return dict(advance=all(checks.values()),**checks)


def recovery():
    rows = o.load(ROOT/"synthetic/fit/choices.csv")
    table = []
    for h in ("350","550","800","all"):
        for m in METHODS:
            sub = [r for r in rows if r["method"]==m and (h=="all" or r["peri"]==h)]
            assert len(sub)==(36 if h=="all" else 12)
            err = [abs(float(r["drag"])-float(r["truth"])) for r in sub]
            table.append(dict(peri=h,method=m,n=len(err),mae=np.mean(err),median=np.median(err),
                              fallback=sum(r["status"]!="ok" for r in sub)))
    return table


def bounds(r):
    upper = 5. if r["method"] in ("extended","wide") or (
        r["method"]=="selected" and r["choice"]=="wide") else 2.5
    return int(min(abs(float(r["drag"])-v) for v in (.1,upper))<1e-8)


def main():
    OUT.mkdir(exist_ok=True)
    paths = [REFERENCE/"complete.json"]
    for panel in ("synthetic","source","collision","full"):
        for stage in (("fit",) if panel=="synthetic" else ("fit","score")):
            d = ROOT/panel/stage
            paths.extend([d/"inputs.json",d/"complete.json",*sorted(d.glob("*.sha.json"))])
    for p in paths:
        o.g.verify(p)
    seal(OUT/"inputs.json",paths+[Path(__file__)])
    summary,paired,changes,support,points = [],[],[],[],{}
    ref = {r["id"]:r for r in o.load(REFERENCE/"objects.csv")}
    for panel in ("source","collision","full"):
        data = o.load(ROOT/panel/"score/individual.csv")
        ids = sorted({r["id"] for r in data})
        by = {(r["id"],r["method"]):r for r in data}
        assert len(by)==len(data)==len(ids)*7
        rows = [by[k,"selected"] for k in ids]
        labels = np.array([r["cloud"] for r in rows])
        idx = bootstrap(labels)
        strata = np.array([r["group"] if panel=="source" else r["cloud"] for r in rows])
        groups = {"all":np.ones(len(ids),bool),**{g:strata==g for g in sorted(set(strata))}}
        methods = (*METHODS,"s13") if panel=="full" else METHODS
        values,failed = {},{}
        for m in methods:
            rec = [ref[k] if m=="s13" else by[k,m] for k in ids]
            x = values[m] = np.array([float(r["s13_km" if m=="s13" else "km"]) for r in rec])
            fail = failed[m] = np.array([int(r["failed"]) for r in rec],bool)
            assert np.isfinite(x).all() and np.all(x[fail]==o.g.FAIL_KM)
            for g,mask in groups.items():
                v = x[mask]
                out = dict(panel=panel,group=g,method=m,n=len(v),median=np.median(v),
                           mean=v.mean(),p90=np.quantile(v,.9),maximum=v.max(),failed=fail[mask].sum(),
                           extreme=((v>10000)&~fail[mask]).sum(),
                           bounds=None if m=="s13" else sum(bounds(r) for r,a in zip(rec,mask) if a))
                summary.append(out)
                if g=="all":
                    points[panel,m] = out
        for g,mask in groups.items():
            sub = [r for r,a in zip(rows,mask) if a]
            norms = [float(r["support_m"]) for r in sub if r["support_m"]]
            support.append(dict(panel=panel,group=g,n=len(sub),valid=len(norms),
                sparse=sum(r["status"]=="sparse" for r in sub),
                angle=sum(r["status"]=="angle" for r in sub),
                domain=sum(r["status"]=="domain" for r in sub),
                inner=sum(r["inner"]=="ok" for r in sub),
                wide=sum(r["choice"]=="wide" for r in sub),
                median_m=np.median(norms),below_2km=sum(n<2000 for n in norms)))
        for i,r in enumerate(rows):
            assert values["selected"][i]==values[r["choice"]][i]
            changes.append(dict(panel=panel,id=r["id"],group=strata[i],status=r["status"],
                       choice=r["choice"],support_m=r["support_m"],days=r["days"],
                       delta=values["selected"][i]-values["coupled"][i],
                       **{m:values[m][i] for m in METHODS},
                       s13=values["s13"][i] if panel=="full" else None))
        for a,b in [(m,"coupled") for m in METHODS if m!="coupled"]+(
                [("selected","s13")] if panel=="full" else []):
            x,y = values[a],values[b]
            lo,hi = np.quantile(np.median(x[idx],1)-np.median(y[idx],1),[.025,.975])
            paired.append(dict(panel=panel,method=a,ref=b,delta=np.median(x)-np.median(y),
                          lower=lo,upper=hi,wins=sum(x<y),ties=sum(x==y),losses=sum(x>y)))
            if panel=="collision" and a=="selected":
                upper = hi
    result = decision(points,upper)
    o.atomic(OUT/"decision.json",result)
    for name,table in (("summary",summary),("paired",paired),("changes",changes),
                       ("support",support),("recovery",recovery())):
        o.save_csv(OUT/(name+".csv"),table)
    seal(OUT/"complete.json",[OUT/"inputs.json",OUT/"decision.json",*OUT.glob("*.csv")])
    o.log(f"S20b diagnostics sealed. Advance {result['advance']}.")


if __name__=="__main__":
    main()
