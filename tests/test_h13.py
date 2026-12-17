import numpy as np
from research.h13_geometry import multipliers
from research.h13_report import paired_range
from research.rolling_eval import threshold


def test_tied_distances_keep_every_equal_neighbour():
    ratios=np.arange(1.,101.)
    training=np.repeat([0.,1.],50)[:,None]
    query=np.array([[.5],[0.]])
    actual=multipliers(training,ratios,query)
    np.testing.assert_allclose(actual,[threshold(ratios),
        np.sqrt(threshold(ratios)*threshold(ratios[:50]))])
    np.testing.assert_allclose(multipliers(training[::-1],ratios[::-1],query),actual)


def test_constant_geometry_reproduces_group_adjustment():
    ratios=np.arange(1.,81.)
    prediction=multipliers(np.ones((80,2)),ratios,np.array([[1.,2.]]))
    np.testing.assert_allclose(prediction,threshold(ratios))


def test_bootstrap_counts_objects_with_all_their_windows():
    y=np.array([10.,10.,10.])
    result=paired_range(y,np.array([10.,10.,20.]),y,np.array(["a","a","b"]))
    np.testing.assert_allclose(result["mean_change"],1/3)
    np.testing.assert_allclose(result["equal_object_change"],.5)
    assert result["low"]==0 and result["high"]==1

