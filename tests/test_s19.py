import numpy as np
import pytest
from research import s19_replay as replay
from research.s19_report import flags, bootstrap, phase
from research.s19_stress import perturb,group


@pytest.mark.parametrize("angle",[-160.,-90.,0.,113.])
def test_phase_geometry(angle):
    a = np.radians(angle)
    geo = replay.geometry([7100*np.cos(a)-7000,7100*np.sin(a),0.],7000)
    assert geo["angle"]==pytest.approx(angle)
    assert geo["radius_diff"]==pytest.approx(100.)


def test_crossings():
    trace = [dict(days=t,angle=a,unwrapped=u) for t,a,u in
             [(0,0,0),(1,170,170),(3,-170,190),(4,150,150)]]
    p = phase(trace)
    assert p["crossings"]==2 and p["last_turns"]==0 and p["max_gap"]==2


def test_flags():
    f = dict(status="ok",peri_km=445,prior_loss_m=370)
    assert not any(flags(f).values())
    assert all(flags(dict(status="angle",peri_km=444,prior_loss_m=371)).values())


def test_bootstrap():
    labels = np.array(["a","b","a"])
    idx = bootstrap(labels)
    assert idx.shape==(10000,3) and np.all((labels[idx]=="b").sum(1)==1)


def test_variants():
    v = replay.variants(50.,-2.,.15)
    assert v==dict(raw=(0,0,.08),state=(50,-2,.08),area=(0,0,.15),s13=(50,-2,.15))


def test_partial_grid(monkeypatch):
    def integrate(y,t,end,*args):
        return y+[(t,end)],None
    monkeypatch.setattr(replay,"integrate",integrate)
    monkeypatch.setattr(replay,"state",lambda y:y)
    path = list(replay.drift([],0,None,60.,[0,30,59,60,90,180]))
    assert path[-1][0]==[(0,60),(60,180)]
    assert path[2][0]==[(0,59)]


def test_domain_bracket(monkeypatch):
    def integrate(y,t,end,*args):
        if end>=180:
            raise ArithmeticError
        return y,None
    monkeypatch.setattr(replay,"integrate",integrate)
    monkeypatch.setattr(replay,"state",lambda y:np.array([replay.o.R+121000,0,0]))
    pred,error = next(replay.drift(None,0,None,60.,[250]))
    assert pred is None and error["last_km"]==121
    assert error["exit_days"]==180/replay.o.DAY


def test_force_scaling():
    env = (None,np.array([-12.,-25.]),None,None,0.)
    for drag,solar in [(.5,1.),(2.,1.),(1.,2.)]:
        e,a = perturb(env,.08,drag,solar)
        np.testing.assert_allclose(a*np.exp(e[1]),.08*drag*np.exp(env[1]),atol=0)
        assert a==.08*solar
    assert group("angle",[0,0,.08])=="fallback"
    assert group("ok",[3000,60,.2])=="saturated"
    assert group("ok",[3000,59,.2]) is None
