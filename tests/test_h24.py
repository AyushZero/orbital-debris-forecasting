import numpy as np
import pytest
from research.h24_audit import rtn
from research.h24_data import prefix,Satrec,DAY
from research.h24_model import scale,matrix,EXTRA
from research.h24_stats import effects,bootstrap,tensor
from research.h24_report import SCOPES


def test_axes_and_sign():
    x=np.array([7000.,0.,0.,0.,7.,0.])
    np.testing.assert_allclose(rtn(x,x+[1,2,-3,0,0,0]),[1,2,-3])


def test_prefix_is_target_free():
    sats=[Satrec.twoline2rv(
        f"1 99999U 00001A   25{d:03d}.00000000  .00000000  00000-0  15000-3 0  9999",
        "2 99999  55.0000  40.0000 2010000  35.0000  15.0000  4.50000000    10")
        for d in range(1,91)]
    feat=prefix(np.arange(90)*DAY,sats)
    assert set(feat)==set(EXTRA)
    assert feat["n30"]==7 and feat["updates"]==15
    other=dict(feat,error=1e9,epoch=1e9,day=317,bstar=100)
    np.testing.assert_array_equal(matrix([feat],"history"),matrix([other],"history"))


def test_calibration_weights_groups_and_clips():
    a=[dict(group="a",ratio=.8)]*100+[dict(group="b",ratio=1.3)]
    assert scale(a)==1.3
    assert scale([dict(group="a",ratio=2)])==1.5
    assert scale([dict(group="a",ratio=.4)])==.75


def test_paired_bootstrap_is_exact_for_constant_change():
    n=np.arange(1,97,dtype=float).reshape(3,4,8)
    delta=np.array([-20,.05,8])
    x=n[...,None]*delta
    for unit,z in bootstrap(n,x,np.zeros((3,4)),reps=35):
        np.testing.assert_allclose(z[:,:3],np.tile(delta,(35,1)))
        assert np.isfinite(z).all()


def test_denominators_and_pair_checks():
    rows=[dict(group=g,method=m,pool="a",start=s,day=s+40*d,n=d+1,
          coverage=.9,loss=d if m=="new" else 0,radius=1) for g in ("a","b")
          for s in SCOPES["primary"] for d in range(8) for m in ("old","new")]
    n,x,*_=tensor(rows,"old","new")
    result=effects(n,x,np.array([[1,1]]),np.ones((1,8)))
    assert result[0,0]==pytest.approx(np.average(np.arange(8),weights=np.arange(1,9)))
    rows[-1]["n"]=42
    with pytest.raises(ValueError):
        tensor(rows,"old","new")
    with pytest.raises(ValueError):
        tensor(rows[:-1],"old","new")



def test_archive_selection_only_known_metadata(tmp_path):
    from zipfile import ZipFile
    from research.h24_zip import Annual2023
    from research.h24_transfer import Annual2026
    for year,reader in ((2023,Annual2023),(2026,Annual2026)):
        p=tmp_path/f"{year}.zip"
        name=f"tle{year}.txt"
        with ZipFile(p,"w") as f:
            f.writestr(name,"data")
            f.writestr("__MACOSX/._"+name,"metadata")
        with reader(p) as f:
            assert [v.filename for v in f.infolist()]==[name]
        with ZipFile(p,"a") as f:
            f.writestr("second.txt","unexpected")
        with reader(p) as f, pytest.raises(ValueError):
            f.infolist()


def test_evaluation_rejects_held_launch_or_future_labels():
    from research.h24_report import evaluate
    for group,epoch in [("held",0),("other",9*DAY)]:
        with pytest.raises(AssertionError):
            evaluate([dict(origin=10*DAY,group="held")],
                     dict(source_groups=[group],latest=epoch),{})
