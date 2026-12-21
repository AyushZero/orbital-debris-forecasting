import numpy as np
import pytest
import torch
from research.dynamic_history import kernel,ROOT,read,DAY
from research.dynamic_fit import Continuous


def test_history_constant_density():
    t=np.array([-14.,-5.6,-.08,0.])
    for frac in (0.,.1,.99):
        np.testing.assert_allclose(kernel(t,frac,np.ones(15)),t*t)


def test_drag_positive_and_integral():
    net=Continuous()
    x=torch.zeros((2,29),dtype=torch.double)
    d=torch.tensor([7.,30.],dtype=torch.double)
    b=torch.tensor([[1.,2.,3.,1.,0.,1.]]*2,dtype=torch.double)
    torch.testing.assert_close(net(x,d,b),1+2*d+3*d*d)
    b[:,3]=.2
    assert (net.dynamics(x,d,b)[2]>0).all()
    net(x,d,b).sum().backward()
    assert all(torch.isfinite(w.grad).all() for w in net.parameters())


@pytest.mark.skipif(not (ROOT/"predictions.json").exists(),reason="local data required")
def test_replay():
    from research.dynamic_forecast import forecast
    from research.orbit_transfer import transform,observed,Satrec
    r=read(ROOT/"inputs-2025.json")[0]
    x=transform([observed(Satrec.twoline2rv(*s)) for s in r["tle"]])[:,:7]
    rows=[a for a in read(ROOT/"predictions.json") if a["id"]==r["id"]]
    days=[(r["epochs"][str(a["h"])]-r["origin"])/DAY for a in rows]
    for a,z in zip(rows,forecast(x,days)):
        np.testing.assert_allclose(a["primary"],z["position_km"],rtol=0,atol=1.e-7)
        assert z["effective_cd_area_mass_m2_kg"]>0
    with pytest.raises(ValueError):
        forecast(x[::-1],days)
