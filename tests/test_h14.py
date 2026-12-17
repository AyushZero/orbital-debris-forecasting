import numpy as np
from research.h14_followup import feedback
from research.h14_geometry import features,guard


def test_feedback_embargo_and_future_independence():
    rows=[dict(day=i,origin=i*86400,epoch=(i+30)*86400,sgp4=100) for i in [0,34,40,80]]
    x=np.ones(4)
    assert np.allclose(feedback(rows,x),[1,1,1.25,1.25])
    rows[2]["sgp4"]=rows[3]["sgp4"]=0
    assert np.allclose(feedback(rows,x)[:3],[1,1,1.25])
    rows[0]["sgp4"]=0
    assert np.allclose(feedback(rows,x)[:3],[1,1,1])


def test_extra_bstar_isolated_from_labels():
    row=dict.fromkeys("ecc perigee altitude flux ap kp age max_gap nobs bstar median_b mad_b drift_b".split(),0.)
    altered=dict(row,bstar=-.001)
    assert np.array_equal(features([row],False),features([altered],False))
    assert not np.array_equal(features([row],True),features([altered],True))
    assert np.array_equal(features([row],True),features([dict(row,sgp4=42)],True))
    assert np.isfinite(features([row],True)).all()


def test_guard_constant_and_ties():
    days=np.repeat(np.arange(4),20)
    result=guard(days,np.zeros((80,2)),np.ones(80)*2,np.ones(80))
    assert result["factor"]==1 and len(result["folds"])==4
