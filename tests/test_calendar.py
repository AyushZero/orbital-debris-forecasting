import numpy as np
import pytest
from research.calendar_data import parse,checksum,DAY
from research.calendar_recalibrate import calibration
from research.calendar_eval import describe
from sgp4.io import compute_checksum


def test_older_style_missing_checksums_and_trailing_checksum():
    a="1 12665U 81053V   17365.96477291 +.00000095 +00000-0 +74327-4 0 0001"[:68]
    b="2 12665 082.9678 326.7267 0033927 236.1384 183.8442 13.8183887683250"
    assert len(a)==len(b)==68
    t,flag=parse(a,b)
    assert flag=="absent" and t>0
    a+=str(compute_checksum(a))
    b+=str(compute_checksum(b))
    assert parse(a,b)==(t,"ok")
    bad=b[:-1]+str((int(b[-1])+1)%10)
    assert parse(a,bad)==(None,"bad_checksum")


def test_recalibration_uses_last_label_and_ceil_quantile():
    past=[dict(epoch=i*DAY,sgp4=i,sgp4_frozen=10.) for i in range(1,21)]
    with pytest.raises(ValueError):
        calibration(past,25*DAY-1)
    r=calibration(past,25*DAY)
    assert r["gap_days"]==5
    assert r["constant"]==19 and r["factor"]==pytest.approx(1.9)


def test_year_report_paired_and_repeated_fragments():
    rows=[dict(id="a",sgp4=10.,restricted=7.,sgp4_frozen=15.),
          dict(id="a",sgp4=20.,restricted=20.,sgp4_frozen=15.)]
    metrics,unc=describe(rows,"pooled")
    assert metrics[1]["ids"]==1 and metrics[1]["pairs"]==2
    assert metrics[1]["wins"]==metrics[1]["ties"]==1
    assert unc[0]["coverage"]==.5
    assert unc[0]["loss"]==pytest.approx(2.5)

