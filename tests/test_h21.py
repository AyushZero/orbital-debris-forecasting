import numpy as np
import pytest
from research.h21 import h12, factors
from research.h21_gate import gated


def weather(old=150,new=150,year=2025):
    end = int(h12.utc(year)/86400)+20
    return end,{str(i):[old if i<end-10 else new] for i in range(end-31,end-3)}


def predict(old,new,year=2025):
    _,w = weather(old,new,year)
    return gated([dict(day=20,fixed=100,blend=50)],year,w)[0]


def test_lag_and_invalid_flux():
    t,w = weather(180,120)
    expected = factors(w,t)
    w[str(t-3)] = [1e8]
    assert factors(w,t)==expected
    w[str(t-4)] = [np.nan]
    with pytest.raises(ValueError):
        factors(w,t)
    del w[str(t-4)]
    with pytest.raises(KeyError):
        factors(w,t)


def test_floor_caps_and_clock():
    for year in (2025,2026):
        calm = predict(150,150,year)
        assert calm["bounded"][0]==calm["gated"][0]==95
        extreme = predict(300,100,year)
        assert extreme["bounded"][0]==pytest.approx(95*1.15*1.1)
        assert extreme["gated"][0]==pytest.approx(95*1.15*1.5)
        assert extreme["gated"][0]==pytest.approx(extreme["peak95"][0],abs=1e-12)


def test_low_and_rising_flux():
    low = predict(140,110)
    assert low["bounded"][0]>low["solar95"][0]>low["gated"][0]==95
    rising = predict(100,200)
    assert rising["bounded"][0]==pytest.approx(95*1.06)
    assert rising["shoulder"][0]==95


def test_taper_and_outcome_independence():
    _,w = weather(180,140)
    rows = [dict(day=20,blend=125,fixed=100,error=0)]
    a,_ = gated(rows,2025,w)
    rows[0]["error"] = 1e8
    b,_ = gated(rows,2025,w)
    assert a["selective"][0]==a["solar95"][0]<a["bounded"][0]
    for name in a:
        np.testing.assert_array_equal(a[name],b[name])


def test_stress_uses_only_lagged_ap():
    from research.h21_diagnostics import stress
    t,w = weather(120,180)
    for value in w.values():
        value.append(30)
    rows = [dict(day=20,fixed=100,blend=100)]
    a = stress(rows,2025,w)[0]["stress"][0]
    assert a==150
    w[str(t-3)] = [500,500]
    assert stress(rows,2025,w)[0]["stress"][0]==a
    w[str(t-4)][1] = -1
    with pytest.raises(ValueError):
        stress(rows,2025,w)
