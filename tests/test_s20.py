import numpy as np
import pytest
from research import s20_fit as fit
from research.s20_report import bootstrap,bounds,decision
from debris.environment import drivers


def test_chronology():
    x = np.array([[d*fit.o.DAY] for d in (0,1,4,7,8,9,10,11)])
    a = fit.split(x)
    b = fit.split(a)
    assert (a[-1,0],b[-1,0])==(9*fit.o.DAY,7*fit.o.DAY)
    assert not len(fit.split(x[:1]))


def test_persistence():
    w = {d:[float(d),d,*([d]*8)] for d in range(100)}
    assert drivers(w,130*fit.o.DAY,100*fit.o.DAY,"persistence")[:3]==(99,59,99)


def test_drag_only():
    e = (np.array([1.]),np.array([-20.,-21.]),1.,2.,3.)
    out = fit.drag_env(e,2.)
    np.testing.assert_allclose(np.exp(out[1]),2*np.exp(e[1]),atol=0)
    assert out[0] is e[0] and out[2:]==e[2:]


def test_projection():
    J = np.array([[1.,0.,1.],[0.,1.,2.],[0.,0.,3.]])
    assert fit.projection(J)==pytest.approx(3.)
    J[2,2] = 0.
    assert fit.projection(J)==pytest.approx(0.)


def test_matched_solver_and_bounds():
    J = np.eye(3)*10000
    b = np.array([0.,0.,-1e6])
    np.testing.assert_allclose(fit.solve(J,b,.5,2.5),fit.o.solve(J,b,.08,[0,1,2]))
    assert fit.solve(J,b,2.,5.)[2]==pytest.approx(4.)
    assert fit.solve(J,-b,2.,5.)[2]==pytest.approx(-.9)
    assert bounds(dict(method="wide",drag=2.5))==0
    assert bounds(dict(method="selected",choice="wide",drag=5.))==1


@pytest.mark.parametrize("wide,expected",[(1.,"wide"),(2.,"coupled"),(None,"coupled")])
def test_selector(monkeypatch,wide,expected):
    x = np.zeros((2,7))
    x[-1,0] = 2*fit.o.DAY
    monkeypatch.setattr(fit,"fit",lambda a: ({"status":"ok"},{"wide":1,"coupled":2}))
    monkeypatch.setattr(fit,"forecast",lambda *args:dict(wide=wide,coupled=2.))
    monkeypatch.setattr(fit,"error",lambda p,t: 20000 if p is None else p)
    assert fit.choose(x)["choice"]==expected


def test_gate():
    p = {(panel,m):dict(median=1.,mean=1.,p90=1.,failed=0)
         for panel in ("collision","full") for m in ("selected","coupled","s13")}
    assert decision(p,-1)["advance"]
    assert not decision(p,0)["advance"]
    p["full","s13"]["mean"]=.8
    assert not decision(p,-1)["advance"]
    labels = np.array(["a","b","a"])
    idx = bootstrap(labels)
    assert idx.shape==(10000,3) and np.all((labels[idx]=="b").sum(1)==1)
