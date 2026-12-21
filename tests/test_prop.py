from pathlib import Path
import pytest
import numpy as np
import torch

ROOT=Path("results/prop-v1")
pytestmark=pytest.mark.skipif(not (ROOT/"scores.json").exists(),reason="local prop-v1 archive required")


def test_laser_two_way():
    from research.prop_laser import range_error
    a=np.array([6378.,0.,0.])
    p=a+[400.,0.,0.]
    assert range_error(p,a,a,800/299792.458)<1.e-9


def test_input_gradients():
    from research.prop_dsgp import elements,orbit,read
    pairs=[r["tle"][-1] for r in read(ROOT/"arcs-2024.json") if r["split"]=="train"][:4]
    x=torch.tensor([elements(p) for p in pairs],dtype=torch.double)
    t=torch.ones(len(x),dtype=torch.double)
    u=torch.zeros(len(x),3,dtype=torch.double,requires_grad=True)
    orbit(x,t,u)[:,0,0].sum().backward()
    delta=torch.zeros_like(u)
    for j in range(3):
        delta.zero_()
        delta[:,j]=1.e-4
        fd=(orbit(x,t,delta)[:,0,0]-orbit(x,t,-delta)[:,0,0])/(2.e-4)
        torch.testing.assert_close(fd,u.grad[:,j],atol=1.e-4,rtol=1.e-3)


def test_local_held_out_replay():
    from research.prop_forecast import forecast,read
    r=next(z for z in read(ROOT/"issued.json") if z["event"]!="2006-026")
    rec=next(z for z in read(ROOT/f"arcs-{r['uid'][:4]}.json") if z["uid"]==r["uid"])
    d=rec["targets"][str(r["h"])]-rec["day"]
    [z]=forecast(rec["tle"],[d],True)
    for m in ("independent","numerical","hybrid","sgp4","dsgp4","esa"):
        np.testing.assert_allclose(z[m],r[m],rtol=0,atol=1.e-5)


def test_seal():
    from research.prop_score import check,read,digest
    check()
    assert digest(ROOT/"issued.json")==read(ROOT/"seal.json")["issued"]
