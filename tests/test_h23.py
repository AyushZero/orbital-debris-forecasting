from collections import Counter
import numpy as np
import pytest
from research.h23_model import spread,weights,policies,predict
from research.h23_followup import taper
from research.h23_broad import augment
from research.h23_report import score


def test_sample_size_and_date_weights():
    rows=[dict(group=g,day=d) for g in ("a","b") for d in (35,40,45,50,80)
          for _ in range(6 if d==40 else 3)]
    idx=spread(rows)
    assert idx==spread(rows) and len(set(idx))==len(idx)
    assert Counter(rows[i]["group"] for i in idx)==Counter(a=9,b=9)
    assert len({rows[i]["day"] for i in idx})==5
    w=weights(rows)
    sums=[sum(x for x,r in zip(w,rows) if r["day"]==d) for d in (35,40,45,50,80)]
    np.testing.assert_allclose(sums,len(rows)/5)


def test_shock_and_missing_history():
    x=np.array([100.,100.,100.,5000.,9000.])
    r=np.array([.6,.6,.1,.1,.1])
    d=np.array([.5,np.nan,.1,.1,.1])
    v=policies(x,x*.1,r,d)
    assert v["pool"][0]==v["selective"][0]==100
    assert v["pool"][1]==90 and v["selective"][1]==88
    assert (policies(x,x*100,r,d)["pool"]==1.25*x).all()
    np.testing.assert_allclose(taper(x,r,d),[100.,95.,95.,4812.5,9000.])


def test_broad_branches_obey_cap():
    rows=[{"ecc":e} for e in (.05,.1,.11,.8)]
    out=augment(rows,np.ones(4)*100,np.ones(4)*90,np.array([10,70,75,300]))
    np.testing.assert_allclose(out["support"],[90,90,100,200])
    assert out["mixed"][0]==30


def test_timing_and_empty_windows():
    with pytest.raises(AssertionError):
        predict([dict(origin=100.)],{},dict(latest=99.))
    tables=dict(summary=[],windows=[],availability=[])
    rows=[dict(start=24,day=24,error=3,method1=4)]
    score(rows,dict(group="a"),("method1",),tables,3)
    assert len(tables["availability"])==48
    assert len(tables["summary"])==1
    assert tables["summary"][0]["minimum"]==1
    assert tables["summary"][0]["windows"]==1


def test_compromise_protects_shocks():
    from research.h23_stress import combine
    x=np.full(4,100.)
    result=combine(x,np.full(4,95.),np.full(4,64.),np.array([.1,.2,.2,.2]),
                   np.array([.1,.2,.26,.4]),np.array([.1,.2,.26,np.nan]))
    np.testing.assert_allclose(result,[95.,80.,100.,80.])
