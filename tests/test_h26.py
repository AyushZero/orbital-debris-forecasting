import numpy as np
import pytest
from research.h26 import brackets, proxies
from research.h26_score import metrics, estimate
from research.h26_ranges import draws


def test_distinct_epochs_and_weight():
    assert brackets([1,3],2) == (1,1,3)
    assert brackets([1,2,2,3],2) == (2,1,3)
    assert brackets([2],2) == (2,None,None)
    a = np.array([1.,0,0])
    p = proxies(a,0*a,4*a,1,3)
    assert p["fixed"] == 0 and p["midpoint"] == 1
    with pytest.raises(ValueError):
        proxies(a,a,a,0,1)


def test_empty_cycles_and_asymmetric_loss():
    np.testing.assert_allclose(metrics(np.array([1.,2.,3.]),np.full(3,2.))[:,1],[.1,0,.9])
    n = np.ones((1,4,8))
    n[:,:,0:5] = 0
    sums = n[...,None]*np.array([.75,3,5])
    w,rejected = draws(n,1,np.random.default_rng(2601),500)
    assert rejected > 0
    np.testing.assert_allclose(estimate((n,sums),w)[:,0],np.tile([.75,3,5,.75],(500,1)))
