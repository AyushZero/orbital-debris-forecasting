import numpy as np
from research.cloud_alt_profile import estimate,profile
from research.cloud_alt_audit import transfer,reliability


def test_two_height_interpolation_with_no_extrapolation():
    low = (300.,-.2,.1,8)
    high = (500.,.2,.1,8)
    g = np.array([150.,300.,400.,500.,900.])
    np.testing.assert_allclose(profile(g,low,high),[-.2,-.2,0,.2,.2])
    np.testing.assert_allclose(profile(g,low,(500.,1.,.2,2)),-.2)
    np.testing.assert_allclose(profile(g,low,(305.,1.,.2,9)),-.2)


def test_altitude_and_log_bias_use_same_past_days():
    d = np.arange(20)
    height = np.where(d<9,320.,900.)
    logs = np.where(d<9,-.1,.8)
    h,r,_,n = estimate(np.stack((d,height,logs)),10,5)
    assert (h,r,n)==(320.,-.1,5)


def test_transfer_excludes_entire_collision_family():
    from research.cloud_cal_score import event
    groups = np.array([event(k) for k in ["iridium","cosmos2251","fengyun","cosmos1408"]])
    x = np.arange(4)
    errors = np.array([100.,200.,4.,5.])
    r = transfer(x,errors,groups)
    errors[:2] = 0.
    assert np.array_equal(r[:2],transfer(x,errors,groups)[:2])
    assert (r[:2]==5).all()


def test_radius_penalizes_excessive_width():
    err = np.ones(5)
    assert reliability(err,err)["quantile_loss"]==0
    assert reliability(err,2*err)["quantile_loss"]>0
    assert reliability(err,err-1)["coverage"]==0
