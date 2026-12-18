import numpy as np
import pytest
import torch
from debris.model import Hybrid, MU
from research.simulator import breakup, initial, atmosphere, trajectory, fit


def test_mass_momentum_and_energy_budget():
    mass,dv,area = breakup(7,12,10.)
    assert mass.sum() == pytest.approx(100)
    np.testing.assert_allclose(mass@dv, 0, atol=1e-11)
    assert .5*mass@(dv**2).sum(1) == pytest.approx(5000.)
    assert np.ptp(area)>0 and np.all(area>0)
    for a,b in zip((mass,dv,area),breakup(7,12,10.)):
        np.testing.assert_array_equal(a,b)
    with pytest.raises(ValueError):
        breakup(7,1,10.)


def test_kepler_return_and_force_backend():
    x = initial(np.zeros(3))
    period = 2*np.pi*np.sqrt(float(x[0])**3/MU)
    env = atmosphere(1.)
    out = trajectory(Hybrid("fixed", forces=set()),env,np.zeros(3),.02,[period])
    np.testing.assert_allclose(out[0],x[:3].numpy(),atol=1e-5)
    net = Hybrid("fixed",forces={"j2","drag"})
    pos = trajectory(net,env,np.zeros(3),.02,[600.])
    expected = next(net.propagate(x,env,torch.tensor(.02,dtype=torch.double),[600.]))
    np.testing.assert_allclose(pos[0],expected[:3].numpy(),atol=1e-6,rtol=0)
    # The drag term observes the product of density and effective area.
    low = trajectory(net,atmosphere(.8),np.zeros(3),.025,[600.])
    np.testing.assert_allclose(low,pos,atol=1e-6,rtol=0)
    with pytest.raises(ValueError):
        fit(net,env,np.zeros((37,3)),True)
