from datetime import date
import numpy as np
from research.precise_predict import history,center,DAY
from research.precise_reference import vector,transform,T
from research.precise_score import components,minimum
from research.precise_fallback import supplemental
from sgp4.api import Satrec


def test_prefix_no_future_and_stale():
    data={i*DAY:str(i) for i in range(20)}
    r=history(data,15.5*DAY)
    assert r['history']==[str(i) for i in range(2,16)]
    assert history(data,21*DAY) is None
    assert history(data,6*DAY) is None


def test_fixed_width_velocity():
    assert vector(b'VL47-41690.5138076-45895.0601507 44284.8164032')==[-41690.5138076,-45895.0601507,44284.8164032]


def test_gps_noon_and_rotation():
    utc=center(date(2023,5,5))
    assert np.datetime64(int(utc),'s')==np.datetime64('2023-05-05T11:59:42')
    y=np.tile([7000.,0.,0.,0.,0.,0.],(len(T),1))
    tem=transform(y,utc+T)
    np.testing.assert_allclose(np.linalg.norm(tem[:,:3],axis=1),7000)
    np.testing.assert_allclose(np.linalg.norm(tem[:,3:],axis=1),.51045,atol=.00001)


def test_pair_and_axes():
    a=np.array([7000.,0.,0.,0.,7.,0.])
    d=components(a,a+[1.,2.,3.,0.,0.,0.])
    assert (d['radial'],d['along'],d['normal'])==(1.,2.,3.)
    t=np.array([-60.,0.,60.])
    y=np.zeros((3,2,6))
    y[:,1,0]=t-15
    y[:,1,1]=4
    y[:,1,3]=1
    r=minimum(y,t)
    assert r['km']==4 and r['t']==75


def test_stale_supplement_only():
    pair=('1 00005U 58002B   00179.78495062  .00000023  00000-0  28098-4 0  4753',
          '2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.82419157413667')
    sat=Satrec.twoline2rv(*pair)
    epoch=(sat.jdsatepoch-2440587.5+sat.jdsatepochF)*DAY
    records={'5':[(pair,epoch)],'6':[(tuple(s.replace('00005','00006') for s in pair),epoch)]}
    for hours,status,n in [(12,'screened',0),(30,'stale_review',1),(49,'expired',0)]:
        cutoff=epoch+3600*hours
        r=supplemental(records,cutoff,[cutoff+1,cutoff+61],5)
        assert r['ledger']['5']['status']==status and len(r['reviews'])==n
