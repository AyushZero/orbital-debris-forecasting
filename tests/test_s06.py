import numpy as np
import pytest
from research.s06_encounter import closest, scenario


def test_minimum_at_sample_and_edges():
    for t0 in (-1.,0.,1.,1.4,3.):
        def relative(t):
            return np.array([t-t0,2.,0.,1.,0.,0.])
        _,(distance,t) = closest(relative,[0.,1.,2.])
        assert t==pytest.approx(np.clip(t0,0.,2.))
        assert distance==pytest.approx(np.hypot(t-t0,2.))
    with pytest.raises(ValueError):
        closest(relative,[1.,1.])


def test_grid_misses_fast_contact():
    r = scenario(90.,.1,103.25)
    assert r["grid_contact"]==0 and r["contact"]==1
    assert abs(r["range_m"]-.1)<.001
    assert abs(r["tca_s"]-103.25)<1e-4
