import numpy as np
import pytest
from research.xyz_predict import ROOT,read,transform,Satrec,observed,predict,DAY
from research.xyz_train import gradient,setup as setup_orbit,propagate,FAIL
from research.xyz_drivers import design


def test_drivers_use_recent_history():
    a=np.ones((81,2))
    assert design(a).shape==(110,)
    assert np.isfinite(design(a)).all()


@pytest.mark.skipif(not (ROOT/"forecasts.json").exists(),reason="local study required")
def test_replay():
    predictions=read(ROOT/"forecasts.json")
    for high in (True,False):
        rec=next(r for r in predictions if (r["per"]>700)==high and r["direct"] is not None)
        x=next(r for r in read(ROOT/f"inputs-{rec['year']}.json") if r["id"]==rec["id"])
        hist=transform([observed(Satrec.twoline2rv(*s)) for s in x["tle"]])[:,:7]
        for h in ("unified","direct"):
            np.testing.assert_allclose(predict(hist,[rec["days"]])[0][h],rec[h],rtol=0,atol=1e-7)


@pytest.mark.skipif(not (ROOT/"extra-training.json").exists(),reason="local study required")
def test_rollout_directional_derivative():
    r=next(r for r in read(ROOT/"extra-training.json") if r["h"]==7)
    args=setup_orbit(r)
    direction=np.array([.6,.8])
    def loss(x):
        p=propagate(args,r,x*direction)
        assert p is not None
        err=np.linalg.norm(p-r["truth"])
        return np.log1p(err**2)+.025*err/r["days"]**1.5
    g=gradient((r,np.zeros(2)))
    assert np.dot(g,direction)==pytest.approx((loss(.0003)-loss(-.0003))/.0006,rel=.015,abs=.005)
