import csv,numpy as np
from pathlib import Path
root=Path("results/coupled-v1")
def summary():
    a=list(csv.DictReader((root/"scores.csv").open()))
    rows=[r for r in a if r["split"]=="test"]
    sets={k:[r for r in rows if r["group"]==k] for k in sorted({r["group"] for r in rows})}
    sets.update(original=[r for r in rows if r["fold"]!="combined"],extra=[r for r in rows if r["fold"]=="combined"],
                validation=[r for r in a if r["fold"]=="combined" and r["split"]=="validation"],
                laser=list(csv.DictReader((root/"laser.csv").open())))
    methods=["sgp4","previous","refreshed","physics","tangent","coupled"]
    with (root/"summary.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["group","h","n","model","median","mean","p90","wins","failures"])
        for k,g in sets.items():
            for h in "137":
                v=np.array([[float(r[m]) for m in methods] for r in g if r["h"]==h])
                if not len(v):continue
                assert np.isfinite(v).all()
                print(k,h,len(v),np.median(v,0).round(2))
                for m,e in zip(methods,v.T):
                    w.writerow([k,h,len(e),m,np.median(e),np.mean(e),np.percentile(e,90),sum(e<v[:,0]),sum(e==20000)])
if __name__=="__main__":
    summary()
