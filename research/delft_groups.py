"""Post-freeze descriptive checks with a launch-cluster bootstrap."""
from pathlib import Path
import csv
import numpy as np

ROOT=Path("results/delft-v1")


def summarize(rows):
    for h in ("1","3","7","30"):
        g=[r for r in rows if r["h"]==h]
        for label,subset in (("all",g),("Breeze-M",[r for r in g if r["event"]=="2009-042"]),
                             ("per<250",[r for r in g if float(r["per"])<250])):
            if not subset:
                continue
            e=np.array([[float(r[k]) for k in ("sgp4","independent","numerical","hybrid","adaptive")] for r in subset])
            print(h,label,len(subset),np.median(e,0).round(2),"p90",np.percentile(e,90,axis=0).round(1))
        groups=sorted(set(r["event"] for r in g))
        rates=[np.mean([float(r["hybrid"])<float(r["sgp4"]) for r in g if r["event"]==k]) for k in groups]
        boot=np.random.default_rng(10).choice(rates,(5000,len(groups))).mean(1)
        print("groups",len(groups),"hybrid win fraction",np.mean(rates),"95%",np.percentile(boot,[2.5,97.5]))


if __name__=="__main__":
    with (ROOT/"test.csv").open() as f:
        summarize(list(csv.DictReader(f)))
