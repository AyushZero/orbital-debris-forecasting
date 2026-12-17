"""Verify the auxiliary risk and orbit-control tables independently of training."""
from collections import Counter
import numpy as np
from pathlib import Path
from debris.prepare import atomic
from research.transfer_data import root,EVENTS
from research.tle_pool import records
from research.external_controls import OUT
from research.risk_study import OUT as RISK
from sklearn.metrics import average_precision_score


def audit():
    summary=records(OUT/"summary.csv")
    assert len(summary)==12
    totals=Counter()
    for event in EVENTS:
        rows=records(OUT/event/"scores.csv")
        base=[r for r in records(root(event)/"frozen/scores.csv") if r["days"]=="30"]
        assert len(rows)==len(base)
        for r,s in zip(rows,base):
            assert all(r[k]==v for k,v in s.items())
        for m in [r for r in summary if r["event"]==event]:
            model=m["model"]
            control=m["baseline"]
            assert len(rows)==int(m["matched"])
            b,a=[np.array([float(r[k+"_km"]) for r in rows]) for k in (model,control)]
            assert np.isfinite(b).all() and np.isfinite(a).all()
            np.testing.assert_allclose([np.median(b),np.median(a),np.median(b-a)],
                        [float(m[k]) for k in ("median_model","median_baseline","median_paired_delta")])
            assert sum(b<a)==int(m["wins"])
            totals[model]+=int(m["wins"])
    data=records(RISK/"predictions.csv")
    assert len(data)==len({r["id"] for r in data})==8287
    assert len({r["mission"] for r in data})==len({(r["mission"],r["fold"]) for r in data})==19
    y=np.array([int(r["label"]) for r in data])
    assert sum(y)==67
    for row in records(RISK/"summary.csv"):
        flags=np.array([int(r[row["rule"]]) for r in data])
        s=np.array([float(r[row["model"]]) for r in data])
        t=-6 if row["rule"]=="latest_rule" else np.array([float(r[row["model"]+"_cut"]) for r in data])
        assert np.array_equal(flags,s>=t)
        tp=int(sum(flags*y))
        fp=int(sum(flags*(1-y)))
        fn=int(sum((1-flags)*y))
        assert (tp,fp,fn)==tuple(int(row[k]) for k in ("tp","fp","fn"))
        np.testing.assert_allclose([average_precision_score(y,s),5*tp/(5*tp+4*fn+fp)],
                                   [float(row["ap"]),float(row["f2"])])
    result=dict(wins=totals,risk_events=len(data))
    atomic(OUT/"audit.json",result)
    print(result)


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Use assertions")
    audit()
