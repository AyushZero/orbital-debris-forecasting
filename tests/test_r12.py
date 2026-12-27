import csv
import numpy as np
from sgp4 import omm,exporter
from sgp4.api import Satrec
from research.r12_reserve import inspect_file
from research.cloud_phase_cycles import unwrap,DAY,TAU


def test_omm_six_digits():
    a=Satrec.twoline2rv('1 00005U 58002B   00179.78495062  .00000023  00000-0  28098-4 0  4753',
                        '2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.82419157413667')
    fields=exporter.export_omm(a,'fixture')
    fields['NORAD_CAT_ID']=123456
    b=Satrec()
    omm.initialize(b,fields)
    assert b.satnum==123456
    for days in (0,30):
        x,y=[s.sgp4(a.jdsatepoch+days,a.jdsatepochF) for s in (a,b)]
        assert x[0]==y[0]==0
        np.testing.assert_allclose(x[1],y[1],rtol=0,atol=1e-5)


def test_quarantine_no_states(tmp_path):
    path=tmp_path/'fixture.csv'
    with path.open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['NORAD_CAT_ID','OBJECT_ID','EPOCH','CREATION_DATE','MEAN_MOTION'])
        for i in ['123456','123457']:
            for date in ('01-01','01-07','01-12','02-14'):
                epoch='2020-'+date
                w.writerow([i,'2020-000A',epoch,'2020-02-01' if i=='123457' and date=='01-12' else epoch,'unused'])
    r=inspect_file(path,'2020-000',['123456','123457'])
    assert r['prefixes']==1 and r['possible']=={30:1,90:0,180:0}


def test_turns_seconds():
    t=np.arange(6)*DAY
    expected=np.arange(6)*15.25
    y,ok=unwrap(t,(expected%1)*TAU,np.full(6,15.25))
    assert ok.all()
    np.testing.assert_allclose(y/TAU,expected)
