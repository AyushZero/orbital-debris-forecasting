from pathlib import Path
import pytest
import numpy as np

ROOT=Path("results/delft-v1")
pytestmark=pytest.mark.skipif(not (ROOT/"issued.json").exists(),reason="local delft-v1 archive required")


def test_singleton_replay():
    from research.delft_forecast import forecast,read
    r=read(ROOT/"issued.json")[0]
    a=next(a for a in read(ROOT/f"arcs-{r['uid'][:4]}.json") if a["uid"]==r["uid"])
    d=a["targets"][str(r["h"])]-a["day"]
    [p]=forecast(a["tle"],[d])
    for m in ("hybrid","independent","numerical","adaptive","sgp4"):
        np.testing.assert_allclose(p[m],r[m],rtol=0,atol=1e-5)
    assert 0<=p["decay_probability"]<=1


def test_no_future_weather(monkeypatch):
    from research import delft_density as density
    w={day:[120]+[4]*8 for day in range(3)}
    monkeypatch.setattr(density,"weather",lambda:w)
    x=density.features(18)
    w[2]=[200,4,4]+[99]*6
    assert density.features(18)==x


def test_selector_ignores_labels():
    from research.delft_fit import read,choose
    r=read(ROOT/"geometry-2007.json")[0]
    r.update(ctx=[0.]*16,init=[0.]*3,hybrid=None)
    gate=read(ROOT/"models.json")["gate"]
    m=choose(r,gate)
    assert m!="hybrid" and choose(dict(r,truth=[0,1,2]),gate)==m
