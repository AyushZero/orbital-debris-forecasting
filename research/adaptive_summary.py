"""Cluster-aware summaries of fresh annual launches. No model selection."""
from pathlib import Path
import csv,json
import numpy as np
from collections import Counter
ROOT=Path("results/adaptive-v1")


def main():
    rows=list(csv.DictReader((ROOT/"test.csv").open()))
    rng=np.random.default_rng(44)
    with (ROOT/"summary.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["sample","days","matched","objects","launches","model","median","mean","p90","wins","launch_win_rate","low95","high95"])
        for name,group in (("all",rows),("2020",[r for r in rows if r["epoch"].startswith("20")])):
            for h in ("1","3","7"):
                g=[r for r in group if r["h"]==h]
                launches=sorted(set(r["group"] for r in g))
                indices=rng.integers(len(launches),size=(5000,len(launches)))
                for m in ("sgp4","unified","coupled","physics","adaptive"):
                    a=np.array([float(r[m]) for r in g])
                    win=a<[float(r["sgp4"]) for r in g]
                    by=np.array([win[[r["group"]==k for r in g]].mean() for k in launches])
                    ci=np.percentile(by[indices].mean(1),[2.5,97.5])
                    w.writerow([name,h,len(a),len(set(r["id"] for r in g)),len(by),m,np.median(a),a.mean(),np.percentile(a,90),sum(win),by.mean(),*ci])
                    if m=="adaptive":
                        print(name,h,len(a),len(by),round(by.mean(),3),ci.round(3))
    for folder in (ROOT,ROOT/"train"):
        arcs=[r for f in folder.glob("arcs-*.json") for r in json.loads(f.read_text())]
        print(folder,len(arcs),len(set(r["event"] for r in arcs)),Counter(h for r in arcs for h in r["targets"]))


if __name__=="__main__":
    main()
