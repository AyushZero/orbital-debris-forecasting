import numpy as np
import pytest
from research.h22_model import design,MODES,adjust
from research.h22_history import history,DAY
from research.h22_transfer import timed


def sample():
    return dict(ecc=.01,perigee=550,altitude=600,inclination=.8,bstar=.001,
                median_b=.0005,mad_b=.00002,drift_b=.0002,rev28=.7,span28=27,
                age=.5,err7=9,err30=200,delta7=.7,delta30=.3,has_hind=1,hind_error=200)


def test_design_excludes_target_and_future_weather():
    r=sample()
    for mode in MODES:
        other=dict(r,error=1e8,sgp4=5000,epoch=1e10,ap=500,flux=1000,day=317)
        np.testing.assert_array_equal(design([r],mode),design([other],mode))
    for mode,keys in (("no_age",["age"]),("no_revision",["rev28","drift_b","median_b","mad_b"]),
                      ("no_history",["delta7","delta30","err7","err30"])):
        np.testing.assert_array_equal(design([r],mode),design([dict(r,**{k:99 for k in keys})],mode))


def test_age_and_missing_hindcast():
    rows=[sample(),dict(sample(),age=3),dict(sample(),delta7=np.nan)]
    radii=np.ones(3)
    x=adjust(rows,{},radii,radii)["shock"]
    assert 2>=x[0]>x[1]>x[2]==1
    with pytest.raises(AssertionError):
        adjust([dict(sample(),age=4)],{},np.ones(1),np.ones(1))


def test_guard_bounds():
    class Constant:
        def predict(self,x):
            return np.log1p([1.,10000.])
    x=adjust([sample()]*2,{"full":Constant()},np.array([100.,100.]),np.array([100.,100.]))
    np.testing.assert_allclose(x["guard"],[100.,225.])
    assert x["blend22"][0]==95


def test_history_ignores_future_epochs():
    # Small synthetic TLE sequence. Shift the epoch only.
    def lines(d):
        return (f"1 99999U 00001A   25{d:03d}.00000000  .00000000  00000-0  15000-3 0  9999",
                "2 99999  55.0000  40.0000 0010000  35.0000  15.0000 14.50000000    10","ok")
    from research.h22_history import h12
    start=h12.utc(2025)
    track={start+d*DAY:lines(d+1) for d in (12,35,40,42,72)}
    r=timed(track,"test","99999",42,2025)[0]
    assert r["age"]==0 and r["has_hind"]
    earlier={t:v for t,v in track.items() if t<=r["origin"]}
    assert list(history(earlier,[r]))==list(history(track,[r]))
    assert not timed(earlier,"test","99999",42,2025)

