import numpy as np
import pytest
from research.h25_features import enrich,DAY,EXTRA
from research.h25_model import calibrate,apply
from research.h25_pool import pooled
from research.h25_missing import relaxed


def test_history_is_unchanged_when_target_changes():
    def lines(day):
        return (f"1 99999U 00001A   25{day:03d}.00000000  .00000000  00000-0  15000-3 0  9999",
                "2 99999  55.0000  40.0000 2010000  35.0000  15.0000  4.50000000    10","ok")
    track={d*DAY:lines(d) for d in range(1,121)}
    first=enrich([dict(id="k",origin=90*DAY)],{"k":track})[0]
    track[120*DAY]=lines(80)
    second=enrich([dict(id="k",origin=90*DAY,error=1e6,epoch=120*DAY)],{"k":track})[0]
    np.testing.assert_allclose([first[k] for k in EXTRA],[second[k] for k in EXTRA])
    assert first["anchor"]>=10 and first["v90"]>=first["v50"]>=first["v10"]>0


def test_launch_weighted_budget_and_blend():
    rows=[dict(group=g,error=100,enhanced=100,phase=v,normalized=v,joint=v,broad=100)
          for g,v in [("a",20),("a",20),("a",20),("b",180)]]
    result=calibrate(rows)
    assert result["budget"]==pytest.approx(95)
    for k in ("phase","joint","normalized","uniform","blend_budget"):
        assert result["factors"][k]==pytest.approx(.95)
    assert result["factors"]["h24"]==1


def test_pool_cap_and_timing_contract():
    a=np.array([100.,100.,100.])
    np.testing.assert_allclose(pooled(a,a,np.array([50,115,250])),[100,105,110])
    params=dict(held=["a"],source=["b"],latest=9*DAY)
    with pytest.raises(AssertionError):
        apply([dict(group="a",origin=10*DAY)],{},params)
    with pytest.raises(AssertionError):
        apply([dict(group="b",origin=30*DAY)],{},params)


def test_looser_label_rule_preserves_prior_matching():
    t=np.array([0.,1.6*DAY,3.8*DAY])
    assert relaxed(t,5*DAY,DAY)==2
    assert relaxed(t,6*DAY,DAY) is None
    assert relaxed(t,6*DAY,3*DAY)==2
    assert relaxed(t,5*DAY,.5*DAY) is None
