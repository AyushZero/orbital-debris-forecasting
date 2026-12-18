import numpy as np
from research.s07_crossfit import folds
from research.s07_orbit import phase,solve,SCALE
from research.s07_report import compare


def test_phase_recovers_large_rotation_from_correct_anchor():
    theta = np.linspace(0.,4.,9)
    pred = np.stack([np.cos(theta),np.sin(theta),theta*0],axis=1)
    x = np.tile([0.,1.,0.,0.,0.,1.,0.],(9,1))
    np.testing.assert_allclose(phase(pred,x,False)[0],theta)
    np.testing.assert_allclose(phase(pred[::-1],x,True)[0],theta[::-1])
    assert phase(pred,x,False)[2][-1]<0


def test_bounded_joint_solution_and_frozen_components():
    J = np.eye(3)*2000/SCALE
    b = np.array([-2000.,4000.,-20000.])
    np.testing.assert_allclose(solve(J,b,.1,[0,1,2]),[500.,-20.,1.])
    np.testing.assert_allclose(solve(J,b,.2,[2]),0.,atol=1e-10)
    np.testing.assert_allclose(solve(J,-b,.002,[2]),0.,atol=1e-10)
    np.testing.assert_allclose(solve(J,b,.02,[0,1]),[500.,-20.,0.])


def test_unequal_groups_and_deterministic_split():
    groups = [np.array([[1.,2.],[3.,4.]]),np.array([[7.,8.],[8.,9.],[9.,10.]])]
    point,ci = compare(groups)
    np.testing.assert_allclose(point[0],[5.,6.])
    np.testing.assert_allclose(ci,1.)
    rows = [dict(id=str(i),cloud="iridium") for i in range(10)]
    np.testing.assert_equal(folds(rows),folds(rows[::-1])[::-1])
    assert sorted(np.bincount(folds(rows)))==[3,3,4]


def test_guard_boundary_and_history_weather(monkeypatch):
    import research.s07_orbit as orbit
    from research.s07_validate import guard
    assert guard(549.99)=="control" and guard(550.)=="coupled"
    x = np.tile([0.,7000000.,0.,0.,0.,7500.,0.],(5,1))
    x[:,0] = np.arange(0,10,2)*orbit.DAY
    class Stop(Exception):
        pass
    def inspect(weather,first,dt,mode):
        assert weather[8]==weather[7] and mode=="observed"
        assert first[0]==0 and dt==8*orbit.DAY
        raise Stop
    monkeypatch.setattr(orbit,"context",inspect)
    import pytest
    with pytest.raises(Stop):
        orbit.estimate(x,.02,None,{7:[1],8:[2]})


def test_ill_conditioned_design_and_zero_residual():
    J = np.ones((10,3))
    assert np.isfinite(solve(J,np.arange(10.),.1,[0,1,2])).all()
    np.testing.assert_allclose(solve(J,np.zeros(10),.1,[0,1,2]),0.)
