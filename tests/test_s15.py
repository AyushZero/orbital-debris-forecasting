import numpy as np
from research.s15_audit import CUT,matches,o
from research.s15_data import pairs
from research.s15_report import bootstrap,decision


def test_chronology_and_windows():
    x = np.array([[CUT-3*o.DAY],[CUT-2*o.DAY],[CUT]])
    assert matches(x,0)=={"1":1}
    assert matches(x-1.,0)=={"1":1,"3":2}


def test_selection_locked_matched_without_replacement():
    def row(k,h,n=5,labels="13",blocked=0):
        return dict(id=str(k),peri=h,status="eligible",blocked=blocked,original=0,
                    labels=labels,n=n,origin=1.)
    rows = [row(2,260),row(1,300),row(3,600),row(4,500,6),row(5,470,5,"1"),
            row(6,250,blocked=1),row(7,350)]
    assert [r["id"] for r in pairs(rows[::-1])]==["1","3","2","4"]


def test_draws():
    clouds=np.array(["a","b","b"])
    assert np.all((clouds[bootstrap(clouds)]=="a").sum(1)==1)


def test_advance_rules():
    p={(h,m):dict(mean=1.,median=2.,p90=4.,failed=0) for h in (3,7,30)
       for m in ("matched","low","s13")}
    assert decision(p,-.1)["advance"]
    assert not decision(p,0)["advance"]
    p[30,"low"]["failed"]=1
    assert not decision(p,-.1)["advance"]
