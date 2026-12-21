import numpy as np
import pytest
from research.transfer_fit import ROOT,read,torch,Orbit
from research.solar_forecast import predict
from research.orbit_transfer import Satrec,observed,transform


def test_zero_weights_constant_acceleration():
    net=Orbit()
    x=torch.zeros((2,32),dtype=torch.double)
    d=torch.tensor([7.,30.],dtype=torch.double)
    torch.testing.assert_close(net(x,d,d,d),d**2+d**3)


@pytest.mark.skipif(not (ROOT/"confirmation/predictions.json").exists(),reason="local validation files required")
def test_independent_replay():
    r=read(ROOT/"confirmation/inputs.json")[0]
    x=transform([observed(Satrec.twoline2rv(*s)) for s in r["tle"]])[:,:7]
    rows=[s for s in read(ROOT/"confirmation/predictions.json") if s["id"]==r["id"]]
    days=[(r["epochs"][str(s["h"])]-r["origin"])/86400 for s in rows]
    for forecast,ref in zip(predict(x,days)["forecasts"],rows):
        np.testing.assert_allclose(forecast["position_km"],ref["expanded"],rtol=0,atol=1e-7)
    with pytest.raises(ValueError):
        predict(x[::-1],days)
