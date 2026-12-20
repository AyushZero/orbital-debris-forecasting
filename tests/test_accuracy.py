import torch
from research.accuracy_fit import PhaseODE, inputs, rotate


def sample():
    r = dict(actual_days=7, altitude=700, ecc=.001, bstar=.0001,
             median_b=.0002, mad_b=0, drift_b=.0001, span=12,
             ode=[6999.,-8.,1.])
    for key, values in (("base",[7000,0,0,0,7,0]),("smooth",[7000,10,0])):
        r.update({key+"_"+k:v for k,v in zip("xyzuvw",values)})
    return r


def test_no_target_or_future_features():
    r = sample()
    a = inputs([r],True)
    b = inputs([dict(r,truth_x=1e20,error_km=99999,s13=1,phase_deg=-50)],True)
    for x,y in zip(a,b):
        torch.testing.assert_close(x,y)
    r["ode"] = None
    c = inputs([r],True)
    for x,y in zip(c,inputs([sample()],False)):
        torch.testing.assert_close(x,y)


def test_phase_dynamics_and_gradient():
    p,t,d,x = inputs([sample()],True)
    net = PhaseODE()
    q = net(d,x)
    torch.testing.assert_close(q,d[:,0]/2)
    torch.testing.assert_close(q,net(d,x,12))
    torch.testing.assert_close(rotate(p,t,q).norm(dim=1),p.norm(dim=1))
    q.sum().backward()
    assert torch.isfinite(net.net[-1].bias.grad).all()
    assert net.net[-1].bias.grad.abs().min()>0
    with torch.no_grad():
        net.net[-1].bias.add_(.5)
    torch.testing.assert_close(net(torch.zeros_like(d),x),torch.zeros_like(q))


def test_reference_cli_keeps_numerical_results():
    import json
    from pathlib import Path
    import numpy as np
    from research.accuracy_compare import compare
    data = json.loads(Path("examples/orbit.json").read_text())
    data["days"] = [1,7]
    result = compare(data)
    assert result["frame"] == "GCRS" and result["default"] == "coupled"
    assert [r["day"] for r in result["comparison"]] == [1,7]
    for item in result["comparison"]:
        assert item["sgp4_code"] == 0
        assert 6e6 < np.linalg.norm(item["sgp4_m"]) < 9e6
        assert "hybrid_m" not in item


def test_portable_bounded_weights():
    import json
    import numpy as np
    from research.accuracy_compare import predict, BUNDLE
    from research.accuracy_guard import SignedPhase
    row = sample()
    weights = json.loads(BUNDLE.read_text())
    p,_,d,x = inputs([row],True)
    torch.testing.assert_close(SignedPhase()(d,x),torch.zeros(1,dtype=p.dtype),atol=1e-15,rtol=0)
    for physics in (True,False):
        out = predict([row],weights,physics)
        np.testing.assert_allclose(np.linalg.norm(out),7000,rtol=1e-12)
        assert np.linalg.norm(out-p.numpy()) <= 7000*.01*(7/30)**2*.75
        if not physics:
            np.testing.assert_array_equal(out,predict([dict(row,ode=None)],weights,False))
