"""Per-fragment effective drag fit and independent future score on the extension cohort."""
from pathlib import Path
import numpy as np
import torch
from debris.model import Hybrid
from debris.prepare import CLEAN, atomic
from debris.report import read
from debris.run import prefix, arcs, context, fingerprint
from research.trajectory_recovery import fit, trajectory
from research.extension import score
from research.catalogue_reference import save_csv

ROOT=Path("results/area-extension")
FOLDS=("fengyun","both2009","cosmos1408")


def estimate(x,weather):
    # x ends at the forecast origin. Freeze weather at each arc start.
    model=Hybrid("fixed")
    pieces=[]
    for i in list(arcs(x,0,24))[:8]:
        t=x[i+1,0]-x[i,0]
        pieces.append((x[i],x[i+1],t,context(weather,x[i],t,"persistence")))
    if not pieces:
        return dict(fit_status="no_arcs")
    target=np.stack([b[1:4] for _,b,_,_ in pieces])
    def positions(area):
        return np.vstack([trajectory(model,a,env,[t],area) for a,_,t,env in pieces])
    try:
        return dict(fit_status="ok",arcs=len(pieces),**fit(positions,target))
    except ArithmeticError as exc:
        return dict(fit_status="failed",reason=str(exc))


@torch.no_grad()
def main():
    ROOT.mkdir(exist_ok=True)
    weather={int(k):v for k,v in read(CLEAN/"weather.json").items()}
    for fold in FOLDS:
        base=Path("results/extension")/fold/"n64"
        ids=read(base/"manifest.json")["ids"]
        out=ROOT/fold
        out.mkdir(exist_ok=True)
        cfg=dict(ids=ids,hash=fingerprint([Path(__file__),Path("research/trajectory_recovery.py"),
            Path("research/extension.py"),CLEAN/"weather.json",*sorted(Path("debris").glob("*.py")),
            *[CLEAN/f"{k}.npy" for k in ids],*[base/f"{k}.json" for k in ids]]))
        stamp=out/"manifest.json"
        if stamp.exists() and read(stamp)!=cfg:
            raise ValueError("Changed inputs")
        atomic(stamp,cfg)
        rows=[]
        for key in ids:
            dest=out/f"{key}.json"
            if not dest.exists():
                x=np.load(CLEAN/f"{key}.npy")
                info=prefix(x)
                row=dict(id=key,fold=fold,status="short_prefix")
                if info is not None:
                    row.update(estimate(x[:info[0]+1],weather))
                    model=Hybrid("fixed",reference=row.get("area",.02))
                    row.update(score(x,weather,{"adaptive":model}))
                    ref=read(base/f"{key}.json")
                    if ref["status"]=="paired":
                        assert row["epoch"]==ref["epoch"]
                        row["fixed_error_km"]=ref["fixed_error_km"]
                atomic(dest,row)
            rows.append(read(dest))
            if len(rows)%16==0:
                print(fold,len(rows),flush=True)
        save_csv(out/"scores.csv",rows)
        pairs=[r for r in rows if "adaptive_error_km" in r and "fixed_error_km" in r]
        a,b=[np.array([r[k+"_error_km"] for r in pairs]) for k in ("fixed","adaptive")]
        fitted=[r for r in rows if "area" in r]
        summary=dict(selected=len(ids),fits=len(fitted),bounds=sum(r["hits_bound"] for r in fitted),
          quartiles=np.quantile([r["area"] for r in fitted],[.25,.5,.75]).tolist(),
          pairs=len(a),wins=int(sum(b<a)),fixed=np.median(a),adaptive=np.median(b),
          median_delta=np.median(b-a),failures=sum(r["status"].startswith("failed") for r in rows))
        atomic(out/"complete.json",summary)
        print(fold,summary,flush=True)


if __name__=="__main__":
    main()
