"""No reserve fixtures. Synthetic catalog and four already-scored development IDs."""
import json
from datetime import datetime,timedelta
import numpy as np
import pandas as pd
import pytest
from sgp4.api import Satrec
from sgp4.exporter import export_omm
from research.r6_evaluate import evaluate,ledger,score,summarize,decode_omm
from research.r6_models import predict,DAY
from research.r6_preflight import BASE,event

def fixture(day,created=None):
    def date(n):return (datetime(2020,1,1)+timedelta(days=n)).isoformat()
    return dict(NORAD_CAT_ID='123456',OBJECT_ID='2001-001A',EPOCH=date(day),OBJECT_TYPE='DEBRIS',
        CREATION_DATE=date(day if created is None else created),CLASSIFICATION_TYPE='U',
        EPHEMERIS_TYPE='0',ELEMENT_SET_NO='1',REV_AT_EPOCH='1',ARG_OF_PERICENTER='20',
        BSTAR='0.000123',ECCENTRICITY='0.002',INCLINATION='80',RA_OF_ASC_NODE='40',
        MEAN_ANOMALY='50',MEAN_MOTION=str(15.1+day*.00001),MEAN_MOTION_DOT='0',MEAN_MOTION_DDOT='0')

def test_full_run(tmp_path):
    rows=[fixture(i) for i in (0,3,10,10,43,45,104,194)]
    rows.extend([fixture(13,15),dict(fixture(10,16),BSTAR='1')])
    def run():
        return evaluate(rows,['123456','123457'],'2001-001',tmp_path)
    result=run()
    assert result['counts']=={'eligible':1,'no_history':1}
    for g in result['horizons'].values():
        assert g['n']==1 and g['decision']=='descriptive' and len(g['models'])==4
        assert 'coverage_all' in g
    r=json.loads((tmp_path/'eligibility.json').read_text())[0]
    assert r['targets']['30']['offset_days']==-1 and len(r['prefix'])==3 and r['late']==2
    with pytest.raises(FileExistsError):run()

def test_selection():
    rows=[fixture(i) for i in (0,5,12,44,45)]
    rows.append(dict(fixture(44),ECCENTRICITY='2'))
    rec,cases=ledger(rows,['123456'],'2001-001')
    assert not cases and 'invalid' in rec[0]['targets'][30]
    rows.append(dict(fixture(12),MEAN_MOTION='13'))
    assert ledger(rows,['123456'],'2001-001')[0][0]['status'].startswith('invalid_prefix')
    with pytest.raises(ValueError):ledger(rows,['123456'],'2001-002')

def test_failure_gate():
    rows=[]
    for i in range(30):
        states={'shared':([1,0,0],True),'sgp4':([2,0,0],True),'least_squares':([3,0,0],True)}
        rows.append(dict(h=30,radius=None,models=score(states,[0,0,0])))
    assert summarize(rows,30)['decision']=='within_family_gate_pass'
    assert summarize(rows[:-1],30)['decision']=='descriptive'
    states['shared']=([np.nan,0,0],True)
    rows[0]['models']=score(states,[0,0,0])
    assert rows[0]['models']['shared']['km']==20000 and summarize(rows,30)['decision']=='gate_failed'

def test_development_replay():
    a=pd.read_csv('results/r12-v1/objects.csv').query("panel=='original' and h==30").set_index('id')
    b=pd.read_csv('results/r3-v1/objects.csv').query("panel=='original' and h==30").set_index('id')
    rows={int(r['id']):r for r in json.loads((BASE/'original.json').read_text())}
    for key in [29784,34099,34327,49587]:
        r=rows[key]
        def convert(pair):
            return decode_omm(export_omm(Satrec.twoline2rv(*pair),'development'))
        sats=[convert(pair)[0] for pair in r['history']]
        t,pair=r['targets']['30']
        _,truth=convert(pair)
        _,states,rad=next(predict(sats,[round(v*1e6) for v in r['times']],{30:round(t*1e6)},[event(r['cloud'])]))
        assert rad>0
        for name,value in score(states,truth).items():
            ref=(b if name=='least_squares' else a).loc[key,name]
            np.testing.assert_allclose(value['km'],ref,atol=.001,rtol=0,err_msg=f'{key} {name}')

def test_guard(tmp_path,monkeypatch):
    from research import r6_lock as lock
    monkeypatch.setattr(lock,'LOCK',tmp_path)
    monkeypatch.setattr(lock,'RUN',tmp_path/'out')
    def blocked():
        raise AssertionError('must not reach membership checks')
    monkeypatch.setattr(lock,'membership',blocked)
    with pytest.raises(FileNotFoundError):lock.execute('a'*64)
    (tmp_path/'authorization.json').write_text('{}')
    with pytest.raises(ValueError):lock.execute('a'*64)
    (tmp_path/'out').mkdir()
    with pytest.raises(ValueError,match='one-shot'):lock.execute('a'*64)
    (tmp_path/'manifest.json').write_text('{}')
    with pytest.raises(ValueError,match='digest'):lock.verify(tmp_path,'a'*64)
    with pytest.raises(ValueError,match='drift'):lock.verify(tmp_path,lock.digest(b'{}'))

def test_prior_seal_schema():
    from research.r6_lock import prior_digest,FAMILY
    row=dict(family=FAMILY,sha256='a'*64)
    assert prior_digest([row])=='a'*64
    with pytest.raises(ValueError):prior_digest([row,dict(row,sha256='b'*64)])
