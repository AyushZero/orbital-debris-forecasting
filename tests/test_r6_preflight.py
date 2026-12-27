import numpy as np
from research.r6_preflight import issued,nearest,synthetic,paired

def test_publication_cutoff_and_duplicates():
    d=86400000000
    end,t=issued([0,2*d,7*d,7*d,13*d,15*d],[0,2*d,14*d,14*d,14*d+1,13*d])
    assert end==14*d and t==[0,2*d,7*d]
    assert not issued([0,3*d,7*d],[0,3*d,14*d+1])[1]
    assert not issued([0,3*d,7*d-1],[0,3*d,7*d])[1]
    assert nearest([45*d,43*d],end,30)==43*d
    assert nearest([45*d+1],end,30) is None

def test_pairing_and_p90():
    a=np.arange(30.)
    result=paired(a,a+1)
    assert result['low']==result['high']==result['delta']==-1
    assert result['wins']==30 and result['tail_ok']
    assert not paired(a*1.06,a)['tail_ok']
    assert paired(a,a)['ties']==30

def test_six_digit_omm():
    synthetic()
