import numpy as np
from research import s10_fit as f


def test_absolute_update_with_prior():
    j = np.diag(2000/f.o.SCALE)
    c = np.array([.4, -.6, .1])
    d = f.proposal(j, 2000*c, c*f.o.SCALE)
    np.testing.assert_allclose(d, 0, atol=1e-9)


def test_trust_and_physical_box():
    j = np.diag(2000/f.o.SCALE)
    c = np.array([2.7, 0., -1.6])
    d = f.proposal(j, np.array([-1e6, 1e6, 1e6]), c*f.o.SCALE)
    np.testing.assert_allclose(d/f.o.SCALE, [3., -1., -1.8])


def test_signed_phase_large_and_small():
    truth = np.array([7e6, 0., 0., 0., 7000., 0.])
    for theta in (-2.8, -.01, 0., 1.7):
        state = 7e6*np.array([np.cos(theta), np.sin(theta), 0.])
        np.testing.assert_allclose(f.angle(state, truth), theta, atol=1e-14)


def test_penalty_scale():
    assert f.objective(np.array([2000., -2000.]), f.o.SCALE) == 5.
