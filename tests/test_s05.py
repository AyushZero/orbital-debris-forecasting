import numpy as np
from research.s05_release import state_at, recover, MODES
from research.simulator import Hybrid, atmosphere, trajectory, TIMES, initial


def test_delayed_parent_and_noiseless_recovery():
    net = Hybrid("fixed",forces={"j2","drag"})
    env = atmosphere(1.)
    dv = np.array([2.,-3.,1.])
    np.testing.assert_allclose(state_at(net,env,dv,0.).numpy(),initial(dv).numpy())
    a = state_at(net,env,dv,60.).numpy()
    b = state_at(net,env,np.zeros(3),60.).numpy()
    np.testing.assert_allclose(a-b,np.r_[np.zeros(3),dv])
    obs = trajectory(net,env,dv,.03,TIMES[:36])
    impulse,area,delay,res = recover(net,env,"hourly",obs)
    assert res.success and delay==0
    np.testing.assert_allclose(impulse,dv,atol=1e-5)
    assert abs(area-.03)<1e-6
    np.testing.assert_equal(TIMES[MODES["late"]],[14400,18000,21600])
