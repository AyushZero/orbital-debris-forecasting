"""Aggregate error summaries. Keep event folds, old archives and SLR separate."""
from research.native_ode import ROOT,np,json
import csv,hashlib
from pathlib import Path


def summary():
    with (ROOT/"ablation.csv").open() as f:
        rows=[r for r in csv.DictReader(f) if r["split"]=="test"]
    with (ROOT/"laser.csv").open() as f:
        laser=list(csv.DictReader(f))
    with (ROOT/"alternatives.csv").open() as f:
        alternatives=list(csv.DictReader(f))
    sets={name:[r for r in rows if r["fold"]==name] for name in sorted(set(r["fold"] for r in rows)-{"combined"})}
    sets.update(folds=[r for r in rows if r["fold"]!="combined"],
                archive=[r for r in rows if r["source"]=="fresh"],
                extra=[r for r in rows if r["source"]=="original" and r["fold"]=="combined"],
                combined=alternatives,CHAMP=[r for r in laser if r["id"]=="26405"],
                ANDE_C=[r for r in laser if r["id"]=="35694"])
    with (ROOT/"summary.csv").open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["population","days","n","objects","model","median_km","mean_km","p90_km","wins","failures"])
        for name,group in sets.items():
            for h in "137":
                g=[r for r in group if r["h"]==h]
                for m in ("sgp4","neural","extended","tree","esa"):
                    if not g or m not in g[0]:continue
                    e=np.array([float(r[m]) for r in g])
                    assert np.isfinite(e).all()
                    writer.writerow([name,h,len(g),len({r["id"] for r in g}),m,np.median(e),e.mean(),np.percentile(e,90),
                                     sum(e<[float(r["sgp4"]) for r in g]),sum(e==20000)])
    files=[*Path("research").glob("native_*.py"),*ROOT.glob("*.csv"),ROOT/"prefix.npz",ROOT/"rows.json",
           ROOT/"issued.json",ROOT/"combined.json",*[ROOT/(k+".json") for k in sets if (ROOT/(k+".json")).exists()]]
    receipt={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    (ROOT/"receipt.json").write_text(json.dumps(receipt,indent=2))


if __name__=="__main__":
    summary()
