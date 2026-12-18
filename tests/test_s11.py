import numpy as np
import pytest
from research.s11_origin import gate, o, historical


def decide(**kwargs):
    args = dict(n=4, span=2*o.DAY, gap=4*o.DAY, full="ok", prior="sparse",
                theta=.2, dp=-500., arc=-50., scale=1000.)
    return gate(**{**args, **kwargs})


def test_sparse_prior_and_signed_switch():
    assert decide() == decide(dp=500., arc=50.) == "splice"


@pytest.mark.parametrize("change,reason", [
    ({"n":3},"cadence"), ({"gap":4*o.DAY+1},"cadence"),
    ({"span":o.DAY},"cadence"), ({"prior":"domain"},"fit"),
    ({"full":"angle"},"fit"), ({"theta":-1.6},"angle"),
    ({"dp":120},"small"), ({"arc":-500},"drift")])
def test_no_switch(change,reason):
    assert decide(**change) == reason


def test_origin_day_weather(monkeypatch):
    x = np.zeros((2,7))
    x[:,0] = [10*o.DAY, 13*o.DAY+50]
    weather = {12: [1], 13: [99]}
    monkeypatch.setattr(o, "context", lambda w, row, dt, mode: (w[13],dt,mode))
    assert historical(x,weather) == ([1],3*o.DAY+50,"observed")
    assert weather[13] == [99]


def test_paired_resampling_uses_same_ids_and_cloud_sizes():
    from research.s11_report import paired
    x = np.array([1., 4., 9., 50., 52.])
    scores = np.column_stack([x, x, x, x-1., x+2.])
    result = paired(scores, np.array(["a","a","a","b","b"]))
    assert result[3]["lower"] == result[3]["upper"] == -1.
    assert result[4]["losses"] == 5
    assert result[1]["ties"] == 5
