"""Verify S09b decisions and report conditional matched-object uncertainty."""
from pathlib import Path
import numpy as np
from research.s09_arcs import ROOT,read,load,receipt,g,save_csv,METHODS,log
from research.s07_report import compare
from research.s08_check import PANELS,ROOT as PREV
from research.s08_run import exclusions


def main():
    folder = ROOT/"report"
    folder.mkdir(exist_ok=True)
    files = [Path(__file__),Path("research/s07_report.py")]
    for sub in ("physics","refine","diagnostics","selection","dev","collision","transfer",
                "collision/scores","transfer/scores"):
        for key in ("inputs","complete"):
            path = ROOT/sub/(key+".json")
            if path.exists():
                g.verify(path)
                files.append(path)
    coverage = {r["id"]:r for r in load(ROOT/"selection/coverage.csv")}
    blocked,_ = exclusions()
    for panel in PANELS:
        blocked.update(r["id"] for r in load(PREV/panel/"model/choices.csv"))
    assert len(coverage)==128 and not blocked.intersection(coverage)
    summary,paired,counts = [],[],[]
    for panel in ("dev","collision","transfer"):
        base = ROOT/panel
        dev = panel=="dev"
        table = load((base if dev else base/"scores")/"individual.csv")
        audit = load(base/"audit.csv")
        by = {(r["id"],r["horizon"],r["method"]):r for r in table}
        assert len(table)==len(by)
        for a in audit:
            r = read(base/(a["id"]+".json"))
            assert r["id"]==a["id"] and r["full"]==a["full"]
            assert r["params"]["rescue"]==r["params"]["segmented" if a["full"] in ("angle","domain") else "full"]
            if not int(a["arcs"]):
                assert r["params"]["segmented"]==r["params"]["raw"]
            if not dev:
                assert float(coverage[a["id"]]["origin"])==r["origin"]
        for h in (("0",) if dev else ("7","30")):
            matched = [r for r in audit if (r["id"],h,"full") in by]
            assert len(matched)==(146 if dev else sum(int(coverage[a["id"]]["match"+h]) for a in audit))
            for r in matched:
                rows = [by[r["id"],h,m] for m in METHODS]
                assert len({s["days"] for s in rows})==1
                assert all(float(s["days"])>=2 for s in rows)
                assert all((s["failed"]=="1")==(float(s["km"])==g.FAIL_KM) for s in rows)
            subgroups = {"all":matched,"rejected":[r for r in matched if r["full"] in ("angle","domain")]}
            subgroups["recovered"] = [r for r in subgroups["rejected"] if int(r["arcs"])>0]
            if not dev:
                subgroups.update({tag:[r for r in matched if coverage[r["id"]]["stratum"]==tag]
                                  for tag in ("low","hash")})
            for c in sorted({s["cloud"] for s in audit}):
                part = [r for r in matched if r["cloud"]==c]
                counts.append(dict(panel=panel,horizon=h,cloud=c,chosen=sum(r["cloud"]==c for r in audit),
                                   matched=len(part),full_ok=sum(r["full"]=="ok" for r in part),
                                   segmented_ok=sum(int(r["arcs"])>0 for r in part),
                                   multiple=sum(int(r["arcs"])>1 for r in part),
                                   rejected=sum(r in subgroups["rejected"] for r in part),
                                   recovered=sum(r in subgroups["recovered"] for r in part)))
                subgroups[c] = part
            for tag,sub in subgroups.items():
                if not sub:
                    continue
                # Only the primary all-object analysis is equal-cloud weighted.
                labels = sorted({s["cloud"] for s in sub}) if tag=="all" and not dev else [None]
                groups = [[r["id"] for r in sub if c is None or r["cloud"]==c] for c in labels]
                for m in METHODS:
                    rows = [by[r["id"],h,m] for r in sub]
                    arrays = [np.array([[float(by[k,h,mode]["km"]) for mode in ("full",m)]
                                        for k in ids]) for ids in groups]
                    point = np.mean([np.quantile(x,[.5,.9],axis=0) for x in arrays],axis=0)
                    valid = [s for s in rows if s["failed"]=="0"]
                    summary.append(dict(panel=panel,horizon=h,group=tag,method=m,n=len(sub),median=point[0,1],
                                        p90=point[1,1],mean=np.mean([float(s["km"]) for s in rows]),
                                        failed=len(rows)-len(valid),extreme=sum(float(s["km"])>10000 for s in valid),
                                        along=np.median([abs(float(s["along"])) for s in valid]) if valid else None))
                    if m=="full" or tag not in ("all","rejected","recovered","low","hash"):
                        continue
                    _,bounds = compare(arrays,909)
                    x = np.vstack(arrays)
                    for j,key in enumerate(("median","p90")):
                        paired.append(dict(panel=panel,horizon=h,group=tag,method=m,reference="full",metric=key,
                                           delta=point[j,1]-point[j,0],lower=bounds[0,j],upper=bounds[1,j],
                                           wins=sum(x[:,1]<x[:,0]),ties=sum(x[:,1]==x[:,0]),losses=sum(x[:,1]>x[:,0])))
    for key,rows in (("summary",summary),("paired",paired),("counts",counts)):
        path = folder/(key+".csv")
        save_csv(path,rows)
        files.append(path)
    receipt(folder/"complete.json",files)
    log("S09b5 receipts, exclusions, arc fallback, matched coverage and paired differences verified.")


if __name__=="__main__":
    main()
