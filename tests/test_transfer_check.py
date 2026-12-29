import numpy as np
import pytest
from research.transfer_check import calendar, score, eligible, paths, simulate


def test_calendar_embargo():
    days=calendar([])
    assert len(days)==40 and np.diff(days).min()>=180
    assert days[0] not in calendar([days[0]+179])
    assert days[1] in calendar([days[1]-1,days[1]+180])


def test_score_units_and_range():
    d=score([0.,2.],1.)
    assert d['crps']==.5 and d['covered']==1
    assert d['error']==pytest.approx(np.log((1+np.exp(2))/2)-1)
    assert score([3],1)['crps']==2
    assert score([3],1)['below']==1
    with pytest.raises(ValueError):
        score([1,np.nan],1)


def test_sampling():
    assert eligible(np.arange(0,180,6),180,6)
    assert not eligible(np.arange(0,150,6),180,6)
    assert not eligible(np.array([0,179]),180,6)
    assert not eligible(np.array([],int),30,6)


def test_prospective_inputs():
    archive={i:[100.,5.,5.] for i in range(-100,500)}
    d=paths(500,[0,200],archive)
    assert d.shape==(3,180,3)
    archive[500]=[200.,20.,20.]
    np.testing.assert_array_equal(d,paths(500,[0,200],archive))
    archive[499]=[127.,5.,5.]
    assert paths(500,[0,200],archive)[-1,0,0]==101.


def test_driver_layout():
    drv=np.array([[[110.,100.,3.],[125.,105.,7.]],[[95.,95.,2.],[155.,132.,10.]]])
    coords=[np.array([['2016-04-01','2016-04-01'],['2016-04-02','2016-04-02']],dtype='datetime64[s]'),
            np.array([[0.,30.],[90.,45.]]),np.array([[50.,0.],[10.,70.]]),np.full((2,2),450.)]
    rho=simulate(drv,*coords)
    for i,j in np.ndindex(2,2):
        one=simulate(drv[i:i+1,j:j+1],*[a[j:j+1] for a in coords])
        assert rho[i,j]==pytest.approx(one.item(),rel=1e-6,abs=0)
