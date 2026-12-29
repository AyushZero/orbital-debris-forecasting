import numpy as np
import pytest
from research.common_weather import select,FIRST,STOP,MEMBERS,SPAN,descriptors,season,support
from research.common_grid import average
from research.common_survival import distribution
from research.common_exposure import at_height


def test_past_only():
    d=STOP+1000
    archive={i:[100.,3.,4.] for i in range(d-162,d)}
    x=descriptors([d],archive)
    archive[d]=[9999,9999]
    np.testing.assert_array_equal(x,descriptors([d],archive))
    starts=np.arange(FIRST,STOP-SPAN,5)
    lib=dict(index=starts,season=season(starts),features=np.tile(x,(len(starts),1)),sd=np.ones(x.shape[1]))
    chosen=select([d],lib,archive)
    assert chosen.shape==(1,MEMBERS)
    assert np.all(np.diff(np.sort(chosen))>=SPAN)
    assert chosen.max()+SPAN<=STOP
    assert not support([d],lib,archive).any()
    archive[d-1]=[100.,10.,10.]
    np.testing.assert_array_equal(support([d],lib,archive),[[False,False,False,False,True,True]])
    with pytest.raises(ValueError):select([STOP-1],lib,archive)


def test_average_is_density_not_log():
    a=np.repeat([[0.,1.],[np.log(3.),np.log(3.)+1]],SPAN,axis=0)
    y=average(a,np.array([[0,SPAN]]))
    np.testing.assert_allclose(y,np.tile([np.log(2.),1+np.log(2.)],(SPAN,1)))


def test_common_count_variance():
    p=distribution(np.tile([.1,.9],(4,1)))
    assert p['common_var']==pytest.approx(2.56)
    assert p['conditional_var']==pytest.approx(.36)
    assert p['shared_sd']>p['independent_sd']
    fixed=distribution(np.tile([[.1],[.3],[.4]],(1,7)))
    assert fixed['shared_sd']==pytest.approx(fixed['independent_sd'])
    assert fixed['common_var']==pytest.approx(0.)
    with pytest.raises(ValueError):distribution(np.array([[np.nan]]))


def test_log_interpolation():
    log=np.tile([0.,2.,4.],(2,1))
    np.testing.assert_allclose(at_height(log,np.array([112.5,125.])),[1.,2.])
    with pytest.raises(ValueError):at_height(log,np.array([99.,110.]))
