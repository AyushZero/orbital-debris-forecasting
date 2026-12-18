from collections import Counter
import numpy as np
import pytest
from research.s14_train import slot, change
from research.s14_score import weak
from research.s14_report import bootstrap, decision


def test_balanced_cycle():
    for k in ("30061","99999"):
        counts = lambda name: Counter(slot(k,e,name) for e in range(1,7))
        assert counts("joint")==counts("state")==counts("area")==dict(native=2,drop=2,plus=1,minus=1)
        assert counts("jitter")==dict(native=4,plus=1,minus=1)
        assert counts("drop")==dict(native=4,drop=2)


def test_perturbation_keeps_history_and_context_consistent():
    r = dict(id="123",base=[0.,0.,.08],context=[4.,0.,0.,.08,1],status="ok",targets={"3":[0.]})
    a,b = [change(r,c,True) for c in ("plus","minus")]
    np.testing.assert_allclose(np.abs(np.subtract(a["base"],b["base"])),[1500,30,.03])
    for q in (a,b,change(r,"drop")):
        assert q["context"][-4:-1]==q["base"] and q["targets"] is r["targets"]
    assert change(r,"drop")["context"][-1]==0
    assert r["context"][-1]==1
    with pytest.raises(AssertionError):
        change(dict(r,status="angle"),"plus")


def test_bounds_and_support():
    assert weak([-3000,0,.008])==weak([0,60,.2])==1
    assert weak([3000,0,.08])==0
    for case in ("plus","minus"):
        r = dict(id="321",base=[0,0,.002],context=[0]*13,status="ok")
        assert .002<=change(r,case)["base"][2]<=.2


def test_parent_counts():
    labels = np.array(["a","a","b"])
    assert np.all((labels[bootstrap(labels)]=="b").sum(1)==1)


def test_gate_enforces_each_horizon():
    points = {(h,c,m):dict(mean=1.,p90=1.,median=1.,failed=0)
              for h in (3,7,30) for c in ("native","perturbed") for m in ("base","guard","candidate")}
    assert decision(points,-.01)["advance"]
    assert not decision(points,0.)["advance"]
    points[30,"native","candidate"]["failed"]=1
    assert not decision(points,-.01)["advance"]
