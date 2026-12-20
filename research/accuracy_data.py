"""Build matched historical development forecasts. No held-out event access."""
from pathlib import Path
import numpy as np
from research import s20_fit as base
from research.s20_fit import o, DATA, EXTRA, CUT
from research.sgp4_states import ROOT as STATES

ROOT = Path("results/accuracy-v1")


def prepare():
    ROOT.mkdir(parents=True, exist_ok=True)
    records = base.records("source") + base.records("full")
    ids = {r["id"] for r in records}
    assert len(ids) == 190 and not ids.intersection(
        r["id"] for r in o.read(Path("results/s22-v1/lock-v2/ids.json")))
    scores = {(r["id"], int(r["horizon"]), r["method"]): r
              for r in o.load(Path("results/s13-v1/score/individual.csv"))
              if r["method"] in ("coupled", "short-joint")}
    refs = {(r["id"], h): r for h in (7, 30)
            for r in o.load(STATES / f"states-{h}.csv") if r["id"] in ids}
    rows = []
    for rec in records:
        k = rec["id"]
        path = ROOT / (k + ".json")
        if path.exists():
            rows.extend(o.read(path))
            continue
        f = o.read((DATA if rec["group"] == "original" else EXTRA) / (k + ".json"))
        start = np.array(f["origin"])
        shift, dp, area = f["base"]
        part = []
        for h in (7, 30):
            if (k, h) not in refs:
                assert rec["panel"] == "source" or (k,h,"coupled") not in scores
                continue
            r = refs[k,h]
            assert float(r["origin"]) == start[0] and r["cloud"] == rec["cloud"]
            dt = float(r["epoch"]) - start[0]
            if rec["panel"] == "source":
                assert float(r["epoch"]) < CUT
            pred = base.forecast(start, dt, {"ode": [shift,dp,area/.08,area/.08]})["ode"]
            truth = np.array([float(r["truth_"+a]) for a in "xyz"])
            xyz = None if pred is None else pred[:3]/1000
            km = o.g.FAIL_KM if pred is None else np.linalg.norm(xyz-truth)
            s13 = None
            if rec["panel"] == "full":
                ctrl = scores[k,h,"coupled"]
                np.testing.assert_allclose(float(ctrl["days"]), dt/o.DAY)
                np.testing.assert_allclose(km, float(ctrl["km"]), atol=1e-4, rtol=1e-7)
                s13 = float((scores[k,h,"short-joint"] if f["status"]=="ok" else ctrl)["km"])
            part.append(dict(**r, ode=None if xyz is None else xyz.tolist(),
                             coupled=km, s13=s13, fit=f["status"], area=area, dp=dp, shift=shift))
        o.atomic(path,part)
        rows.extend(part)
    assert sum(r["s13"] is not None for r in rows) == 196
    print(len(rows), "matched rows", flush=True)
    o.atomic(ROOT/"matched.json",rows)


if __name__ == "__main__":
    prepare()
