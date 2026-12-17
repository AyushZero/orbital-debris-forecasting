import numpy as np

from research.h19 import adjust, calibration


def previous(error=12):
    return [
        dict(group=group,error=error,blend=10,fixed=15)
        for group in ("a","b","c") for _ in range(10)
    ]


def test_calibration_embargo_and_fallback():
    day = 86400
    assert calibration([(30*day,previous())],35*day-1)==({}, {}, 0, "")
    factors,fallback,count,last = calibration([(30*day,previous())],35*day)
    assert count==3 and last==30*day
    assert np.isclose(factors["a"],np.sqrt(1.2))
    assert fallback=={"a":True,"b":True,"c":True}
    factors,fallback,_,_ = calibration([(30*day,previous(5))],35*day)
    assert factors["a"]==.9 and not any(fallback.values())


def test_current_labels_cannot_change_current_radii():
    day = 86400
    rows = [dict(row,day=start,origin=start*day,epoch=(start+30)*day)
            for start in (0,40) for row in previous()]
    original, ledger = adjust(rows)
    for row in rows[30:]:
        row["error"] = 200
    changed, changed_ledger = adjust(rows)
    assert [r["combined"] for r in original]==[r["combined"] for r in changed]
    assert ledger==changed_ledger
