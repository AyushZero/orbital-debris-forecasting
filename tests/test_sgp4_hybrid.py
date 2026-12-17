import numpy as np
from sgp4.api import Satrec
from research.phase_ml import angle,rotate,CAP,BASIC,FULL
from research.sgp4_states import clone
from research.tle_pool import pool


def test_geometry_and_cap():
    x=np.array([[7000.,0,0,0,7,0],[0,7100,0,0,0,7]])
    np.testing.assert_array_equal(rotate(x,np.zeros(2)),x[:,:3])
    y=rotate(x,np.array([1.,-.04]))
    np.testing.assert_allclose(angle(x,y),[CAP,-.04])
    np.testing.assert_allclose(np.linalg.norm(y,axis=1),[7000,7100])
    np.testing.assert_allclose(rotate(x,angle(x,y)),y)


def test_bstar_clone_and_unchanged_pool():
    s=Satrec.twoline2rv("1 00005U 58002B   00179.78495062  .00000023  00000-0  28098-4 0  4753",
                        "2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.82419157413667")
    jd,frac=s.jdsatepoch,s.jdsatepochF
    for t in (0,7,30):
        a=s.sgp4(jd+t,frac)
        b=clone(s,s.bstar).sgp4(jd+t,frac)
        assert a[0]==b[0]==0
        np.testing.assert_allclose(a[1:],b[1:],rtol=0,atol=1e-7)
    row=dict(id="5",origin=3,median_b=s.bstar,mad_b=0,bstar=s.bstar,ecc=s.ecco,altitude=700)
    assert abs(pool(row,{1:s,2:s,3:s},jd,frac)["shift"])<1e-15
    assert pool(row,{2:s,3:s},jd,frac)["shift"]==0


def test_feature_contract():
    assert set(BASIC)<set(FULL)
    assert set(FULL)==set("altitude ecc inclination flux ap kp bstar median_b mad_b drift_b count span".split())




def test_regularized_area_weak_and_strong_signal():
    from research.energy_area import ridge,PRIOR
    x=np.array([0.,100.,200.])
    a=7000000.-2*x
    assert ridge(np.zeros(3),a,100)==PRIOR
    assert np.isclose(ridge(x,a,0.),2*PRIOR)
    assert PRIOR<ridge(x,a,300)<ridge(x,a,100)<2*PRIOR
    assert ridge(x,7000000.+x,1)==.002
    assert ridge(x,7000000.-20*x,1)==.2


def test_local_separation_at_boundaries():
    from research.event_adaptation import split
    from debris.prepare import DAY,utc,DATES
    cutoff=utc(DATES["iridium"])+90*DAY
    def case(i,cloud,start):
        return dict(id=str(i),cloud=cloud,origin=cutoff+start*DAY,epoch=cutoff+(start+30)*DAY)
    rows=[case(1,"iridium",-37),case(2,"cosmos2251",-36),
          case(3,"cosmos2251",0),case(4,"fengyun",2)]
    _,train,test,excluded=split(rows,"both2009",90)
    assert [r["id"] for r in train]==["1"]
    assert [r["id"] for r in test]==["3"]
    assert excluded==1


def test_angles_wrap_at_opposite_signed_longitudes():
    phi=np.deg2rad(179.)
    x=np.array([[np.cos(phi),np.sin(phi),0,-np.sin(phi),np.cos(phi),0]])
    y=np.array([[np.cos(-phi),np.sin(-phi),0]])
    np.testing.assert_allclose(angle(x,y),[np.deg2rad(2.)],atol=1e-12)
