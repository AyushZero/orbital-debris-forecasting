import numpy as np
import pytest
from research.s21_fit import BLOCKS, conditions, observe, o
from research.s21_score import score
from research.s21_report import GROUPS, decision, summarize


def test_grid_and_noise():
    assert len(BLOCKS)==12
    for b in BLOCKS:
        cases = list(conditions(*b))
        assert cases==list(conditions(*b))
        assert len({c["case"] for c in cases})==14
        assert {c["group"] for c in cases}=={"clean",*GROUPS}
        noise = [c["noise_shift"] for c in cases if c["group"]=="noise"]
        assert len(set(noise))==4 and cases[-1]["noise_shift"]==noise[0]


def test_no_future_input(monkeypatch):
    x = np.arange(77.).reshape(11,7)
    old = x.copy()
    monkeypatch.setattr(o,"adjust",lambda a,b,c:a+b+c)
    z = {c["case"]:observe(x,c) for c in conditions(350,1.)}
    for f in (.5,2.):
        np.testing.assert_array_equal(z[f"persistent_{f}"],z[f"reverted_{f}"])
    np.testing.assert_array_equal(z["irregular"],x[[0,2,5,6,10]])
    np.testing.assert_array_equal(z["sparse"],x[[0,6,10]])
    np.testing.assert_array_equal(z["noise_0"][:-1],x[:-1])
    np.testing.assert_array_equal(x,old)


@pytest.mark.parametrize("pred,truth,expected",[(None,None,None),(1,None,None),(None,1,20000)])
def test_exit(pred,truth,expected):
    r = score(pred,truth)
    assert r["km"]==expected and r["truth_exit"]==(truth is None)
    assert r["pred_exit"]==(pred is None)


def test_support():
    rows = [dict(method="wide",block="a",case=str(i),**score(p,t))
            for i,(p,t) in enumerate([(1,None),(None,1),(None,None)])]
    out,x = summarize("stress",30,"wide",rows)
    assert out["truth_exits"]==2 and out["predicted_exits_all"]==2
    assert out["exits"]==1 and x=={("a","1"):20000}


def test_gate():
    p = {(h,g,m):dict(median=1 if m=="wide" else 2,mean=2,p90=3,exits=0)
         for h in (7,30) for g in ("stress",*GROUPS) for m in ("coupled","wide")}
    assert decision(p,"wide")["advance"]
    p[30,"reverted","wide"]["p90"] += .001
    assert not decision(p,"wide")["advance"]
    p[30,"reverted","wide"]["p90"] = 3
    p[7,"stress","wide"]["median"] = 2
    assert not decision(p,"wide")["advance"]
