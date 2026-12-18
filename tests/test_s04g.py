import numpy as np
import torch
from debris.model import Hybrid, elements, cartesian
from debris.prepare import DAY
from research.compiled_orbit import propagate, inputs
from research.s04g_state import fit, adjust, reverse, solve
from research.simulator import initial, atmosphere


def test_reverse_round_trip():
    net = Hybrid("fixed")
    env = list(atmosphere(1.))
    # Nonzero synthetic body coordinates for full force dynamics.
    env[0][:,0] = 1.49e11
    env[0][:,4] = 3.84e8
    x = initial([0.,1.,0.])
    times = np.array([0.,230.,3700.])
    end = list(propagate(net,x,env,.02,times[1:],60.))[-1]
    y = reverse(elements(end).numpy(),times,.02,*inputs(net,env))
    np.testing.assert_allclose(cartesian(torch.from_numpy(y[0])).numpy(),x.numpy(),atol=.02,rtol=0)


def test_parameter_scales_and_bounds():
    state = initial([1.,0.,0.])
    shifted = adjust(state.numpy(),100.,5.)
    diff = elements(torch.tensor(shifted))-elements(state)
    np.testing.assert_allclose(diff.numpy(),[5.,0.,0.,0.,0.,100./float(state[:3].norm())],atol=1e-7)
    u,cond = solve(np.diag([1.,100.]),np.array([-10000.,20000.]))
    np.testing.assert_allclose(u,[-3000.,30.])
    assert cond==1.


def test_weather_and_sparse_fallback(monkeypatch):
    import research.s04g_state as mod
    x = np.column_stack(([0.,DAY,2*DAY],np.tile(initial([0.,0.,0.]).numpy(),(3,1))))
    assert fit(x[:2],None,.02,{})["status"]=="sparse"
    def check(weather,row,dt,mode):
        assert weather[2]==weather[1]==[17.]
        return None
    monkeypatch.setattr(mod,"context",check)
    monkeypatch.setattr(mod,"inputs",lambda *_: ())
    def outside(*args):
        raise ArithmeticError()
    monkeypatch.setattr(mod,"reverse",outside)
    assert fit(x,None,.02,{1:[17.],2:[99.]})["status"]=="domain"
