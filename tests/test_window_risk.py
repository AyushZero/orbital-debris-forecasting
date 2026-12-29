"""Physics and statistical controls independent of a catalogue or web server."""
import numpy as np
import pytest
from scipy.stats import ncx2, norm
from research.encounter import disk, simulate, validate
from research.window_benchmark import cases
from research.window_risk import analyze, swept_probability, corrected_interval


def probability(*args):
    return swept_probability(*args)['probability']


@pytest.mark.parametrize('scale',[.08,.4,1.,4.])
def test_zero_window_is_instantaneous_ball(scale):
    r=np.array([.11,-.2,.33])
    p=probability(r,[1.,2.,3.],np.eye(3)*scale**2,0,0,.5)
    assert p==pytest.approx(ncx2.cdf((.5/scale)**2,3,r@r/scale**2),abs=1e-8)


def test_centered_isotropic_capsule():
    # Integrate the Gaussian over the cylinder and two caps independently.
    from scipy.integrate import quad
    R=.85
    cdf=lambda z: -np.expm1(-.5*(R*R-z*z))
    truth=(norm.cdf(.3)-norm.cdf(-.7))*cdf(0)
    truth+=quad(lambda z:cdf(z)*(norm.pdf(.3+z)+norm.pdf(-.7-z)),0,R)[0]
    got=probability([0,0,0],[0,0,1],np.eye(3),.3,.7,R)
    assert abs(got-truth)<1e-8


def test_reversal_rotation_shift_and_nesting():
    pos=np.array([.3,.8,-.1])
    vel=np.array([1.,.4,.3])
    c=np.array([[.3,.04,.14],[.04,1.2,-.24],[.14,-.24,.38]])
    a,b,R=.24,.61,.5
    q=np.linalg.qr(np.random.default_rng(11).normal(size=(3,3)))[0]
    p=probability(pos,vel,c,a,b,R)
    assert abs(p-probability(pos,-vel,c,b,a,R))<1e-8
    assert abs(p-probability(pos+.1*vel,vel,c,a+.1,b-.1,R))<1e-8
    assert abs(p-probability(q@pos,q@vel,q@c@q.T,a,b,R))<1e-8
    assert probability(pos,vel,c,0,0,R)<p<probability(pos,vel,c,a+1,b+1,R)


def test_long_window_matches_projected_disk():
    cov=np.array([[.01,0,.02],[0,.5,0],[.02,0,1.]])
    r=np.array([.33,.1,.8])
    p=probability(r,[0,0,1],cov,30,30,.5)
    assert abs(p-disk(r[:2],cov[:2,:2],.5))<1e-8


def test_correlated_boundary_does_not_factorize():
    c=np.eye(3)
    c[0,2]=c[2,0]=.9
    args=[.8,0.,.2],[0.,0.,1.]
    assert abs(probability(*args,c,0,3,1)-probability(*args,np.eye(3),0,3,1))>.01


def test_invalid_geometry():
    for c in (np.zeros((3,3)),np.diag([-1,1,1]),np.eye(3)*np.nan):
        with pytest.raises(ValueError):
            probability(np.zeros(3),np.ones(3),c,1,1,1)
    with pytest.raises(ValueError):
        probability(np.zeros(3),np.zeros(3),np.eye(3),1,1,1)


def test_no_observed_disagreements_does_not_imply_certainty():
    lo,hi=corrected_interval(.2,0,0,20000)
    assert lo<.2<hi
    assert corrected_interval(0,0,0,20000)[1]>0


def test_same_nonlinear_event_and_seed():
    case=cases()['encounter_edge']
    result=analyze(case,samples=4096,seed=17)
    direct=simulate(*validate(case),result['nominal']['tca_s'],4096,17)
    assert result['direct_hits']==direct['hits']
    assert result['direct_interval']==direct['interval95']
    assert result['control']['probability']==pytest.approx(.2968886,abs=1e-7)
    assert 'window_edge' in result['nominal']['plane_warnings']
