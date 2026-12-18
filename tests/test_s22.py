import numpy as np
import pytest
from research.s22_forecast import match, o
from research.s22_report import compare, decision
from research.s22_lock import rank,history


def test_selector_independent_of_order():
    ids = ["11","9","1"]
    assert sorted(ids,key=rank)==sorted(reversed(ids),key=rank)
    assert len(set(map(rank,ids)))==3


def test_prefix_cutoff(tmp_path,monkeypatch):
    from research import s22_lock
    monkeypatch.setattr(s22_lock,"DEST",tmp_path)
    (tmp_path/"tracks").mkdir()
    a = np.zeros((5,8))
    a[:,0] = np.array([0,6,14,15,30])*o.DAY
    np.save(tmp_path/"tracks/1.npy",a)
    before = history("1")
    a[3:,1:] += 42
    np.save(tmp_path/"tracks/1.npy",a)
    np.testing.assert_array_equal(before,history("1"))
    assert len(before)==3


@pytest.mark.parametrize("h,tol",[(7,.5),(30,1.)])
def test_matching(h,tol):
    start = 10000.
    times = start+np.array([0,h-tol,h+tol])*o.DAY
    assert match(times,start,h)==times[1]
    times[1] -= 1
    times[2] += 1
    assert match(times,start,h) is None


def test_gate():
    p = {(h,m):dict(mean=1.,p90=1.,failed=0) for h in (7,30) for m in ("selected","coupled")}
    assert decision(p,-1)["supported"]
    assert not decision(p,0)["supported"]
    p[7,"selected"]["failed"] = 1
    assert not decision(p,-1)["supported"]


def test_paired():
    y = np.array([3.,5.,100.,10.])
    stats = compare(y-2,y)
    assert stats["lower"]==stats["upper"]==-2 and stats["wins"]==4
    assert compare(y,y)["ties"]==4
