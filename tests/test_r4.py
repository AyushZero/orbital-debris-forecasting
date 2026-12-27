import numpy as np
import pandas as pd
from research.r4_cloud import sliced,directions
from research.r4_recovery import release
from research.r4_close import transfer

def test_joint_geometry():
    u=directions()
    np.testing.assert_allclose(np.linalg.norm(u,axis=1),1)
    p=np.array([[1.,1.,0.],[-1.,-1.,0.]])
    assert not sliced(p,p[::-1],u).any()
    assert sliced(p,p*[1,-1,1],u).mean()>.1

def test_breakup_momentum():
    _,mass,dv=release(np.random.default_rng(404),64)
    np.testing.assert_allclose(mass@dv,0,atol=1e-9)
    np.testing.assert_allclose(np.average((dv**2).sum(1),weights=mass),.01**2)

def test_reference_lag():
    a=pd.DataFrame(dict(id=[1,1,2,2,3,4],day=[50,47,45,49,50,19],
                        learned=[1,2,3,4,5,6],area=1))
    scale,n=transfer(a,a.iloc[0])
    assert n==1 and np.isclose(scale,4)
