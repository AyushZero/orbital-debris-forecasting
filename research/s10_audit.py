"""Post hoc S10 boundary and cadence audit. No new targets."""
from pathlib import Path
import numpy as np
from research.s10_fit import ROOT, o, track, history
from research.s09_select import OUT, PREV, PANELS, exclusions


def axes(x):
    return 1/(2/np.linalg.norm(x[:,1:4],axis=1) - np.sum(x[:,4:7]**2,axis=1)/float(o.MU))


def main():
    folder = ROOT/"audit"
    folder.mkdir(exist_ok=True)
    blocked, files = exclusions()
    for panel in PANELS:
        p = PREV/panel/"model/choices.csv"
        files.append(p)
        blocked.update(r["id"] for r in o.load(p))
    for p in (OUT/"locked.json", ROOT/"report/complete.json", ROOT/"dev/inputs.json",
              ROOT/"dev/complete.json"):
        o.g.verify(p)
        files.append(p)
    o.receipt(folder/"inputs.json", [*files, Path(__file__), Path("research/s08_run.py")])
    prior = o.read(OUT/"ids.json")
    ids = {r["id"] for r in prior}
    assert len(ids)==128 and not ids.intersection(blocked)
    blocked.update(ids)
    flow = []
    for r in o.load(OUT/"flow.csv"):
        n = sum(s["cloud"]==r["cloud"] for s in prior)
        assert n == int(r["chosen"])
        flow.append(dict(cloud=r["cloud"], unused_under_s09=int(r["eligible"])-n))
    scores = {r["id"]:r for r in o.load(ROOT/"dev/individual.csv") if r["method"]=="coupled"}
    rows = []
    for r in o.load(ROOT/"dev/audit.csv"):
        k = r["id"]
        assert k in blocked
        s = scores[k]
        x, target = history(track(r["cloud"],k))
        assert x[-1,0] == float(r["origin"])
        a = axes(x)
        flags = [np.isclose(abs(float(s["shift"])),3000), np.isclose(abs(float(s["dp"])),60),
                 any(np.isclose(float(s["area"]),v) for v in (.008,.2))]
        rows.append(dict(id=k, cloud=r["cloud"], status=r["status"], km=float(s["km"]),
                         phase=int(flags[0]), p=int(flags[1]), area=int(flags[2]), active=int(sum(flags)),
                         n=len(x), last_gap_days=(x[-1,0]-x[-2,0])/o.DAY if len(x)>1 else None,
                         prior_median_abs_m=np.median(abs(np.diff(a[:-1]))) if len(x)>2 else None,
                         last_step_m=a[-1]-a[-2] if len(x)>1 else None,
                         held_change_m=axes(target[None])[0]-a[-1], days=s["days"]))
    o.save_csv(folder/"bounds.csv", rows)
    o.save_csv(folder/"reserve.csv", flow)
    o.atomic(folder/"blocked.json", sorted(blocked))
    o.receipt(folder/"complete.json", [folder/k for k in
              ("inputs.json", "bounds.csv", "reserve.csv", "blocked.json")])
    o.log("S10b audited existing manifests and development constraints only.")


if __name__ == "__main__":
    main()
