"""Freeze H18 as an additional temporal comparison alongside the H17 test."""
import sys
from pathlib import Path
from unittest.mock import patch
import numpy as np
from threadpoolctl import threadpool_limits
from research.h18 import (ROOT, OLD, FIXED, read, load, col, train, base, feedback,
                          design, verify, seal, digest, save_csv, metrics, h16_model)
from research.h17_transfer import DEST as TRANSFER

DEST = ROOT/"transfer"


def main(action):
    DEST.mkdir(exist_ok=True)
    verify(ROOT/"complete.json")
    verify(ROOT/"protocol.json")
    verify(TRANSFER/"inputs.json")
    config = read(FIXED)
    model, latest = train()
    inputs = {p.as_posix():digest(p) for p in [Path(__file__),FIXED,ROOT/"training.json",ROOT/"complete.json"]}
    rehearsal = action=="rehearse"
    if not rehearsal:
        verify(DEST/"frozen.json")
        verify(TRANSFER/"complete.json")
    source = ROOT if rehearsal else TRANSFER
    year = 2025 if rehearsal else 2026
    summaries = []
    def raw(rows):
        return np.clip(np.expm1(model.predict(design(rows))),1,15000)
    for group in config["anchors"]:
        past = h16_model.observations(group,year-1)
        with patch.object(h16_model,"ROOT",source):
            rows = h16_model.observations(group,year)
        reference = ([r for r in load(ROOT/"50"/"predictions.csv") if r["group"]==group]
                     if rehearsal else load(TRANSFER/f"{group}-predictions.csv"))
        assert [(r["id"],r["day"]) for r in rows]==[(r["id"],r["day"]) for r in reference]
        assert min(col(rows,"origin"))-max(latest,max(col(past,"epoch")))>=5*86400
        y = col(rows,"sgp4")
        np.testing.assert_allclose(y,col(reference,"error"))
        fixed = col(reference,"fixed" if rehearsal else "constant")
        scale = base.multipliers(base.coords(past),col(past,"sgp4")/raw(past),base.coords(rows))
        direct = feedback(rows,raw(rows)*scale)
        blend = np.sqrt(fixed*(direct*config["constant"]))
        if rehearsal:
            np.testing.assert_allclose(blend,col(reference,"blend"),rtol=1e-12)
        else:
            save_csv(DEST/f"{group}.csv",[dict(id=r["id"],day=r["day"],error=y[i],
                     fixed=fixed[i],blend=blend[i],direct=direct[i]) for i,r in enumerate(rows)])
        for name,x in dict(fixed=fixed,blend=blend,direct=direct).items():
            stats = metrics(y,x)
            summaries.append(dict(group=group,method=name,gap=abs(stats["coverage"]-.9),**stats))
    if rehearsal:
        seal(DEST/"frozen.json",inputs)
        print("All H18 primary blend predictions reproduced.")
    else:
        save_csv(DEST/"summary.csv",summaries)
        save_csv(DEST/"macro.csv",[dict(method=m,**{k:np.mean([r[k] for r in summaries if r["method"]==m])
                 for k in ("loss","coverage","gap","median_km","mean_excess")}) for m in ("fixed","blend","direct")])
        seal(DEST/"complete.json",{p.as_posix():digest(p) for p in DEST.glob("*.csv")})


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["rehearse"],["run"]):
        raise ValueError("Use rehearse or run with assertions enabled")
    with threadpool_limits(limits=1):
        main(sys.argv[1])
