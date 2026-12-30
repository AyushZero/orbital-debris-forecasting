import numpy as np
import pandas as pd
import pytest
from research.radar_breakup import below,R,support
from research.radar_selection import weights,projected
from research.radar_campaigns import histogram
from research.radar_decay import fit

def test_weight_overlap():
    a=pd.Series(['a','a','b'])
    np.testing.assert_allclose(weights(a,pd.Series(['a','b'])),[.25,.25,.5])
    with pytest.raises(ValueError):weights(a,pd.Series(['c']))

def test_projection():
    a=np.array([[0.,0.],[3.,4.]])
    assert projected(a,a,None)==0
    assert projected(a,a[:1],[1.,0.])==0
    assert projected(a,a[:1],None)>0

def test_residence():
    a=R+500
    np.testing.assert_array_equal(below(a,0,np.array([400,500,600])),[0,0,1])
    assert below(a,.02,500)==pytest.approx(.5-.02/np.pi)
    with pytest.raises(ValueError):below(a,1.,500)

def test_orbit_support():
    x=np.array([[R+465,0,np.radians(82),0]])
    assert support(x,'cosmos1408')['fraction']==1
    with pytest.raises(ValueError):support(x,'iridium')

def test_histogram():
    mask=np.zeros((40,1800),bool)
    mask[10:,60:70]=True
    _,_,v=histogram(mask,(0,40,4,10,60),1)
    assert v[0]==3 and sum(v)==3
    mask[15:,70:80]=True
    with pytest.raises(ValueError):histogram(mask,(0,40,4,10,60),1)

def test_event_split():
    a=pd.DataFrame({'family':['both2009']})
    with pytest.raises(ValueError):fit(a,a,[],'loss')

