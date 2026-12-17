from types import SimpleNamespace
import numpy as np
import pytest
from research.rolling_sgp4 import DAY,nearest
from research.rolling_fit import splits
from research.rolling_eval import OPTIONS,before,choose,threshold,radii
from research.rolling_rank import issue,START


def test_embargo_global_and_group():
    def row(stage,t,event,day,k):
        return dict(split=stage,origin=t*DAY,epoch=(t+30)*DAY,event=event,day=day,id=k)
    sample=[row("fit",100,"a",60,"1"),row("cal",132,"b",260,"2"),
            row("cal",136,"b",260,"3"),row("cal",180,"a",300,"1"),row("test",220,"z",60,"4")]
    parts=splits(sample)
    assert len(parts["excluded"])==2
    assert before([sample[:1]],135*DAY)==sample[:1]
    with pytest.raises(ValueError):
        before([sample[:1]],134*DAY)
    sample[-1]["id"]="1"
    with pytest.raises(AssertionError):
        splits(sample)


def test_policy_requires_support_and_tail_control():
    batch=[dict.fromkeys(OPTIONS,100.) for _ in range(20)]
    for r in batch:
        r["history"]=96
        r["smooth"]=80
    assert choose(batch[:19])=="sgp4"
    assert choose(batch)=="smooth"
    for r in batch[:4]:
        r["smooth"]=101
    assert choose(batch)=="sgp4"


def test_order_statistic_and_cold_start():
    assert threshold(np.arange(1,21))==19
    with pytest.raises(ValueError):
        threshold(np.arange(5))
    cal=[dict(sgp4=40,adaptive=20,scale=10)]*20
    cfg=radii(cal,[])
    assert cfg["sgp4_frozen"]==cfg["sgp4_rolling"]==4
    assert cfg["adaptive_constant"]==20


def test_nearest_label_limits():
    t=np.array([0.,29.,31.,33.])
    assert nearest(t,30.,1.)==1
    assert nearest(t,30.,.99) is None


def test_issue_excludes_future_elements(monkeypatch):
    cutoff=START["cz6a"]+60*DAY
    times=cutoff+DAY*np.array([-3.,-1.,0.,1.])
    sats=[SimpleNamespace(jdsatepoch=100+i,jdsatepochF=0.) for i in range(4)]
    def fake(t,s,i,target,weather):
        assert len(t)==len(s)==3 and i==2 and max(t)==cutoff
        assert target.jdsatepoch==132
        return None,dict(altitude=600.,bstar=-.001)
    monkeypatch.setattr("research.rolling_rank.inputs",fake)
    model=SimpleNamespace(predict=lambda x:np.zeros(len(x)))
    models={m:(model,["altitude"],1) for m in ("history","frozen")}
    a,failed=issue({"1":(times,sats)},60,{},models)
    assert not failed and a[0]["abs_bstar"]==.001

