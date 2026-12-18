"""Descriptive sensitivity to shared truth support and omitted grid blocks."""
from pathlib import Path
import numpy as np
from research.s21_report import OUT, ROOT, DEST, GROUPS, METHODS, decision, summarize, o, seal


def main():
    folder = ROOT/"sensitivity"
    folder.mkdir(exist_ok=True)
    files = [DEST/"complete.json",OUT/"complete.json",OUT/"inputs.json"]
    for p in files:
        o.g.verify(p)
    seal(folder/"inputs.json",files+[Path(__file__)])
    rows = [r for r in o.load(DEST/"individual.csv") if r["group"]!="clean"]
    blocks = sorted({r["block"] for r in rows})
    influence,common = [],[]
    for omitted in ["none",*blocks]:
        points = {}
        for h in (7,30):
            for g in (("stress",) if h==7 else ("stress",*GROUPS)):
                panel = [r for r in rows if r["block"]!=omitted and int(r["horizon"])==h
                         and (g=="stress" or r["group"]==g)]
                for m in METHODS:
                    points[h,g,m] = summarize(g,h,m,panel)[0]
        for m in ("wide","selected"):
            checks = decision(points,m)
            influence.append(dict(omitted=omitted,method=m,advance=checks["advance"],
                 failed=" ".join(k for k,v in checks.items() if not v and k!="advance"),
                 delta=points[30,"stress",m]["median"]-points[30,"stress","coupled"]["median"]))
    for h in (7,30):
        for m in METHODS:
            subset = [r for r in rows if int(r["horizon"])==h and r["method"]==m
                      and not int(r["truth_exit"])]
            a,b = [{(r["block"],r["rho"]):r for r in subset if r["group"]==g}
                   for g in ("persistent","reverted")]
            keys = sorted(a.keys()&b.keys())
            assert all(a[k]["history"]==b[k]["history"] for k in keys)
            x,y = [np.array([float(d[k]["km"]) for k in keys]) for d in (a,b)]
            common.append(dict(horizon=h,method=m,n=len(keys),persistent=np.median(x),
                           reverted=np.median(y),worse=sum(y>x),median_change=np.median(y-x)))
    o.save_csv(folder/"common.csv",common)
    o.save_csv(folder/"influence.csv",influence)
    seal(folder/"complete.json",[folder/"inputs.json",folder/"common.csv",folder/"influence.csv"])
    o.log("S21b2 common-support and 12 omitted-block checks saved.")


if __name__=="__main__":
    main()
