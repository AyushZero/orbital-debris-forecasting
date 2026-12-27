import numpy as np
from types import SimpleNamespace
from research.r5_paths import noise
from research.r5_score import scale
from research.r5_encounters import pc
from research.r5_esa import covariance

def test_shared_noise():
    rows=list(noise(np.array([4,5,4]),['a','a','b']))
    assert len(rows)==25
    for i in range(1,25,2):
        for a,b in zip(rows[i],rows[i+1]):
            np.testing.assert_equal(a,-b)
        area,state,w=rows[i]
        assert area[0]==area[1] and area[1]!=area[2]
        assert state[0,0]!=state[1,0] and len(w)==186

def test_no_target_scale():
    mask=np.array([True,True,False])
    r=np.array([1,3,2])
    assert scale(np.array([1,6,1000]),r,mask)==scale(np.array([1,6,0]),r,mask)==2

def test_projected_disk():
    v=np.array([0.,0.,1.])
    assert np.isclose(pc(5*v,v,np.eye(3),1.),1-np.exp(-.5))

def test_correlation_order():
    row=SimpleNamespace(t_sigma_r=2,t_sigma_t=3,t_sigma_n=4,t_ct_r=.1,t_cn_r=.2,t_cn_t=.3)
    np.testing.assert_allclose(covariance(row,'t'),[[4,.6,1.6],[.6,9,3.6],[1.6,3.6,16]])
