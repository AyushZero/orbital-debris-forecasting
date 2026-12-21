from pathlib import Path
import pytest
import numpy as np

ROOT=Path("results/storm-v1")
pytestmark=pytest.mark.skipif(not (ROOT/"issued.json").exists(),reason="needs local storm evaluation")


def test_storm_replay():
    from research.storm_score import read,issue,reconstructed,ARMS
    uid=read(ROOT/"issued.json")[0]["uid"]
    arc=next(r for r in read(ROOT/"arcs-2022.json") if r["uid"]==uid)
    r=read(ROOT/"geometry-2022.json")[0]
    [p]=issue([dict(r,pair=arc["tle"][-1],init=reconstructed(arc))],{uid:arc})
    ref=read(ROOT/"issued.json")[0]
    for m in ARMS:
        np.testing.assert_allclose(p[m],ref[m],rtol=0,atol=1e-5)


def test_storm_rejects_test_labels():
    from research.storm_fit import fit,select
    for fn in (fit,select):
        with pytest.raises(AssertionError):
            fn([{"split":"test"}],"hybrid")


def test_forecast_storm():
    from research.forecast_storm import forecast,read
    pairs=read(Path("results/prop-v1/example.json"))
    [r]=forecast(pairs,[3])
    assert r["h"]==3 and len(r["independent"])==3
    with pytest.raises(ValueError):
        forecast(pairs,[5])
