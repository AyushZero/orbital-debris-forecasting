import numpy as np
import pytest
from research.cartesian_ode import derivative,ROOT,read,MU
from research.orbit_transfer import Satrec,observed,transform
from research.cartesian_forecast import forecast
from research.high_forecast import forecast as high


def test_drag_in_rotating_frame():
    bodies=np.tile([1.5e11,1.e8,0.,3.8e8,1.e7,0.],(2,1))
    params=np.array([[.1,0.,.1,.2,3.,1.]])
    y=np.array([7.e6,0.,0.,0.,7500.,200.])
    args=(np.array(bodies),np.zeros(9),np.full(41,np.log(1e-12)),params)
    delta=derivative(0.,y,*args,1.)-derivative(0.,y,*args,0.)
    u=y[3:]-np.cross([0.,0.,7.292115e-5],y[:3])
    np.testing.assert_allclose(delta[3:],-.05*1e-12*np.linalg.norm(u)*u,atol=1e-13)
    assert u@delta[3:]<0


@pytest.mark.parametrize("specialist",[True,False])
def test_frozen_replay(specialist):
    path=ROOT/("high-predictions.json" if specialist else "issued.json")
    if not path.exists():
        pytest.skip("Local results required")
    rows=read(path)
    rec=next(r for r in rows if specialist or r["per"]<445 and r["cartesian"] is not None)
    inputs=read(ROOT/("high-inputs.json" if specialist else f"inputs-{rec['year']}.json"))
    r=next(r for r in inputs if r["id"]==rec["id"])
    x=transform([observed(Satrec.twoline2rv(*s)) for s in r["tle"]])[:,:7]
    days=[(r["epochs"][str(rec["h"])]-r["origin"])/86400]
    if specialist:
        pred=high(x,days)[0]
        np.testing.assert_allclose(pred["position_km"],rec["energy"],atol=1e-6,rtol=0)
    else:
        pred=forecast(x,days)[0]
        for k in ("candidate","previous","cartesian"):
            np.testing.assert_allclose(pred[k],rec[k],atol=1e-6,rtol=0)
