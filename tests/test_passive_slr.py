import numpy as np
import pandas as pd
import pytest
from research.passive_observations import seconds,sessions,points
from research.passive_reference import interpolate
from research.passive_score import two_way,balanced


def test_rollover():
    assert seconds(0,86394,15.5)==86415.5
    assert seconds(0,86394,86415.5)==86415.5
    assert seconds(0,4200,4199)==4199
    with pytest.raises(ValueError):
        seconds(0,0,-1)


def test_middle_once():
    rows=pd.DataFrame(dict(tx=[8,2,12,905,2000]))
    assert [r.tx for r in sessions(rows)]==[12,2000]


def test_delay_and_identity(tmp_path,monkeypatch):
    import research.passive_observations as mod
    monkeypatch.setattr(mod,'RAW',tmp_path)
    p=tmp_path/'starlette_202303.np2'
    header='h2 YARL 7090 5 13 3 ILRS\nh3 starlette 7501001 1134 7646 0 1 1\n'
    block='h4 1 2023 3 16 0 0 0 2023 3 16 0 1 0 0 0 0 0 {} 0 2 0\n11 10 .01 std 2\n'
    p.write_text(header+block.format(1)+block.format(0))
    assert len(list(points(True)))==1
    assert len(list(points(True,False)))==2
    assert next(points(True))[0]=='07646'


def test_interpolate_utc():
    times=np.arange(20)*180.
    x=np.column_stack([times,times/360,times**2/360**2,np.ones(20)])
    np.testing.assert_allclose(interpolate(x,1530.),[4.25,4.25**2,1.])
    with pytest.raises(ValueError):
        interpolate(x,10.)


def test_range_and_projection():
    x=np.array([[1.,0,0],[2.,0,0]])
    a=np.zeros_like(x)
    b=a.copy()
    b[:,0]=.5
    np.testing.assert_allclose(two_way(x,a,b),[.75,1.75])
    assert two_way(x,a,b)[1]==two_way(x,b,a)[1]


def test_daily_weight():
    df=pd.DataFrame(dict(day=[1,1,1,2],lead=1,sat='x',shared=[0,0,0,100],regression=1,
        sgp4=2,delta=0,vs_reg=0,win=0,robust_win=0,robust_loss=0))
    assert balanced(df).shared.iloc[0]==50
