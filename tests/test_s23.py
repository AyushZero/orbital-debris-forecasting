import numpy as np
import pytest
from research import reconstruct as old
from research.release_solver import impulse_start,estimate
from research.s23_study import generate,schedule
from research.s23_report import prefer,momentum


def test_linear_impulse_only():
    a = np.array([[1.,1.,0.],[0.,2.,1.],[0.,1.,2.],[2.,1.,0.]])
    truth = np.array([1.,-3.,5.])
    x = np.array([0.,0.,0.,0.,30.])
    result = impulse_start(lambda v:a@(v[:3]-truth),x)
    np.testing.assert_allclose(result,np.r_[truth,0.,30.])
    assert not x[:3].any()


def test_consensus():
    vals = [dict(delay=v,failed=int(v==1)) for v in (1,48,50,210)]
    assert old.consensus(vals,[0,240])==(50.,False)
    assert old.consensus(vals[:-1],[0,240])==(120.,True)


def test_schedules_and_holdout():
    data,truth = generate(23)
    late = schedule(data,"late")
    bad = schedule(data,"contaminated")
    assert len(truth)==len(data["tracks"])==12
    for t,l,b in zip(data["tracks"],late["tracks"],bad["tracks"]):
        assert t["position_m"][-3:]==l["position_m"]
        assert np.max(t["seconds"])<=21600
        diff = np.array(b["position_m"])-t["position_m"]
        assert np.count_nonzero(diff)==int(t["id"]%4==0)
    old.validate(late)
    late["tracks"][0]["seconds"][-1]=86400
    with pytest.raises(ValueError):
        old.validate(late)


def test_known_noiseless_interior():
    from research.simulator import initial
    parent = initial(np.zeros(3)).tolist()
    dv = [1.,-4.,2.]
    t = np.arange(1,7)*3600.
    obs = old.predict(parent,55.,dv,.036,t)
    r = estimate(parent,[0.,240.],dict(id=0,seconds=t,position_m=obs))
    assert not r["failed"]
    assert r["delay"]==pytest.approx(55.,abs=.01)
    assert r["area"]==pytest.approx(.036,abs=.00001)
    np.testing.assert_allclose(r["dv"],dv,atol=1e-5)


def test_decision_and_momentum():
    d = dict(delta_m=-1.,delta90_m=0.,failed_change=0)
    assert prefer(d)
    for k in d:
        assert not prefer(dict(d,**{k:1}))
    assert momentum([dict(mass=m,dv0=v,dv1=0,dv2=0) for m,v in [(2,3),(3,-2)]])==0

def test_optional_refinement(monkeypatch):
    from research import breakup
    monkeypatch.setattr(breakup,"predict",lambda *args:np.zeros((3,3)))
    r = dict(failed=0,delay=40.,dv=[1.,2.,3.],area=.02,id=1)
    track = dict(id=1,seconds=[500,1000,1500],position_m=np.full((3,3),50.))
    data = dict(parent=None,tracks=[track])
    result = dict(fallback=False,shared=[r])
    updated = breakup.apply(data,result)
    assert updated["shared"][0]["refinement"]=="below_threshold"
    assert "refinement" not in r
    with pytest.raises(ValueError):
        breakup.apply(data,dict(result,fallback=True))
    track["id"]=2
    with pytest.raises(ValueError):
        breakup.apply(data,result)


def test_failed_refinement_keeps_base(monkeypatch):
    from research import breakup
    from types import SimpleNamespace
    monkeypatch.setattr(breakup,"predict",lambda *args:np.zeros((3,3)))
    monkeypatch.setattr(breakup,"least_squares",lambda *args,**kwargs:SimpleNamespace(success=False,nfev=30))
    track = dict(seconds=[500,1000,1500],position_m=np.full((3,3),51.))
    r = dict(failed=0,delay=40.,dv=[1.,2.,3.],area=.02,id=1)
    updated = breakup.refine(None,track,r)
    assert updated["refinement"]=="failed_kept_base" and updated["dv"]==r["dv"]
