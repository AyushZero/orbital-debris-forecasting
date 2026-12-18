"""Final S23 outlier diagnostic. Refine from frozen ordinary fits only."""
from pathlib import Path
import numpy as np
from research import breakup
from research.s23_initialized import DEST,ROOT,JOBS,name,o,seal

OUT = ROOT/"refinement"


def main():
    OUT.mkdir(exist_ok=True)
    paths = [DEST/"inputs.json",DEST/"complete.json",ROOT/"locked.json",
             *sorted(DEST.glob("*.sha.json"))]
    for p in paths:
        o.g.verify(p)
    seal(OUT/"inputs.json",paths+[Path(__file__),Path(breakup.__file__)])
    rows = []
    for s,p in JOBS:
        label = f"{s}-{p}"
        data = o.read(ROOT/(label+".json"))
        old = o.read(DEST/(name((s,p,False))+".json"))
        updated = breakup.apply(data,old)
        o.atomic(OUT/(label+".json"),updated)
        truth = o.read(ROOT/f"{s}-truth.json")
        for a,b,t in zip(updated["shared"],old["shared"],truth,strict=True):
            assert a["id"]==b["id"]==t["id"]
            err = lambda v: np.linalg.norm(np.array(v["position_24h_m"])-t["end"])
            group = ("damaged" if t["id"]%4==0 else "intact") if p=="contaminated" else p
            rows.append(dict(seed=s,group=group,id=t["id"],status=a["refinement"],
                             peak=a["peak_residual_m"],before=err(b),after=err(a),
                             area_pct=100*abs(a["area"]/t["area"]-1),
                             kick_error=np.linalg.norm(np.array(a["dv"])-t["dv"])))
    assert len(rows)==108
    summary = []
    for g in ("hourly","late","intact","damaged","contaminated"):
        sub = [r for r in rows if r["group"]==g or
               (g=="contaminated" and r["group"] in ("damaged","intact"))]
        a,b = [np.array([r[k] for r in sub]) for k in ("after","before")]
        summary.append(dict(group=g,n=len(a),wins=sum(a<b),ties=sum(a==b),losses=sum(a>b),
            before=np.median(b),after=np.median(a),old90=np.quantile(b,.9),new90=np.quantile(a,.9),
            failed=sum(r["status"].startswith("failed") for r in sub)))
    gate = all(not r["failed"] and (r["after"]<r["before"] and r["new90"]<r["old90"]
               if r["group"]=="damaged" else r["ties"]==r["n"] if r["group"]!="contaminated" else True)
               for r in summary)
    o.save_csv(OUT/"individual.csv",rows)
    o.save_csv(OUT/"summary.csv",summary)
    o.atomic(OUT/"decision.json",dict(recommend=bool(gate)))
    seal(OUT/"complete.json",[OUT/"inputs.json",OUT/"decision.json",*OUT.glob("*.csv"),
                            *[OUT/f"{s}-{p}.json" for s,p in JOBS]])
    o.log(f"S23b2 outlier refinement evaluated. Recommend option on synthetic data {gate}.")


if __name__=="__main__":
    main()
