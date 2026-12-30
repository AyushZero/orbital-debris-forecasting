"""Offline catalogue and event checks using the artificial orbit fixture."""
import json
import struct
import time
from pathlib import Path

import numpy as np
import pytest
from sgp4.api import Satrec
from sgp4.exporter import export_omm

from orbital_lab import catalog, live
from orbital_lab.contacts import first_contact
from orbital_lab.scenario import scenario


@pytest.fixture
def demo(tmp_path, monkeypatch):
    original = Satrec.twoline2rv(*json.loads(Path('examples/orbit.json').read_text())['tle'][0])
    original.intldesg = '00001A'
    row = export_omm(original, 'Artificial')
    now = (original.jdsatepoch - 2440587.5 + original.jdsatepochF)*86400
    rows = [dict(row, NORAD_CAT_ID=100000+i, MEAN_ANOMALY=row['MEAN_ANOMALY']+i)
            for i in range(101)]
    monkeypatch.setattr(catalog, 'CACHE', tmp_path)
    monkeypatch.setattr(catalog, 'fetch', lambda: rows)
    monkeypatch.setattr(time, 'time', lambda: now)
    monkeypatch.setattr(live, 'indian_ids', lambda rows: {'100001'})
    live.population.cache_clear()
    yield original, now, rows
    live.population.cache_clear()


def test_public_scope(demo):
    row = demo[2][0]
    assert catalog.eligible(row)
    for launch in catalog.BLOCKED:
        assert not catalog.eligible(dict(row, OBJECT_ID=launch+'A'))
    assert not catalog.eligible(dict(row, OBJECT_TYPE='DEBRIS'))
    assert not catalog.eligible(dict(row, OBJECT_ID=''))


def test_cache_and_replay(demo, monkeypatch):
    key, stamp, rows, warning = catalog.load()
    assert not warning and len(rows)==101
    def offline():
        raise OSError('offline')
    monkeypatch.setattr(catalog, 'fetch', offline)
    assert catalog.load()[3] is None
    (catalog.CACHE/'attempt').unlink()
    monkeypatch.setattr(time, 'time', lambda: stamp+8000)
    assert 'offline' in catalog.load()[3]
    assert catalog.load(key)[2]==rows
    monkeypatch.setattr(time, 'time', lambda: stamp+7*86400)
    with pytest.raises(ValueError, match='six days'):
        live.live_window({})
    with pytest.raises(ValueError, match='Invalid snapshot'):
        catalog.load('../latest')
    (catalog.CACHE/(key+'.json')).write_bytes(b'bad')
    with pytest.raises(ValueError, match='checksum'):
        catalog.load(key)


def test_omm_display_and_direct_seed(demo):
    sat, now, _ = demo
    blob = live.live_window({'epoch':now})
    n, = struct.unpack('<I',blob[:4])
    d = json.loads(blob[4:4+n])
    assert d['objects'][1]['india'] and d['objects'][0]['id']=='100000'
    y = np.frombuffer(blob[4+n:],'<f4').reshape(31,101,6)
    for k in (0,15,30):
        error,p,v = sat.sgp4(sat.jdsatepoch,sat.jdsatepochF+k/1440)
        assert error==0
        np.testing.assert_allclose(y[k,0],np.r_[p,v],rtol=1e-7,atol=1e-7)
    source = d['config']
    seed,_ = live.seed(source,15.25,'100000')
    _,p,v = sat.sgp4(sat.jdsatepoch,sat.jdsatepochF+15.25/86400)
    np.testing.assert_allclose(seed[0],np.r_[p,v]*1000,atol=1e-5,rtol=0)
    assert len(live.orbit(dict(source=source,id='100000')))==145
    with pytest.raises(ValueError):
        live.seed(source,0,'100000','100000')
    with pytest.raises(ValueError):
        live.seed(dict(source,epoch=now+9*86400),0,'100000')


@pytest.mark.parametrize('kind',['breakup','collision'])
def test_hypothetical_branch(demo, kind):
    key,now,*_ = catalog.load()
    source=dict(mode='live',snapshot=key,epoch=now,mass=500,radius=.5,auto=True)
    cfg=dict(mode='event',kind=kind,source=source,target='100000',at=11.25,
             count=8,seed=5,hours=1,density=1.,energy=30000,threshold=2,
             mass=1000,impactor=10,angle=45)
    if kind=='collision':
        cfg['partner']='100001'
    d=scenario(cfg)
    event=d['event']
    assert event['hypothetical'] and event['catalogue']['shown']==48
    assert event['catalogue']['eligible']==100-(kind=='collision')
    others=[o for o in d['objects'] if o.get('catalogue')]
    assert len(others)==48
    assert all(o['id'] not in ('100000',cfg.get('partner')) for o in others)
    if kind=='collision':
        assert event['collision']['original_distance_km']>1
        assert event['collision']['partner']['id']=='100001'


def test_swept_curved_path_and_prior_overlap():
    y=np.zeros((2,1,6))
    y[:,0,0]=3
    y[:,0,3]=[-.2,.2]
    _,candidates=live.sweep(np.zeros_like(y),y,.001)
    assert candidates==[(0,0,0)]
    bodies=[dict(radius_m=.5,catalogue=True),dict(radius_m=.5)]
    y=np.zeros((3,2,6))
    y[:,0,0]=[0,1,-1]
    t=np.array([0.,60.,120.])
    assert first_contact(y,t,bodies)[0]>60
    bodies[1]['catalogue']=True
    assert first_contact(y,t,bodies) is None


def test_custom_incoming_and_comparison(demo):
    key,now,*_=catalog.load()
    src=dict(mode='live',snapshot=key,epoch=now,mass=500,radius=.5,auto=True)
    req=dict(mode='event',kind='incoming',source=src,target='100000',at=0.,
             count=8,seed=5,hours=1,density=1.,energy=30000,threshold=2,
             mass=1000,impactor=10,angle=45,
             custom=dict(frame='rtn',position=[0,.1,0],velocity=[0,-100,0],
                         target_radius_m=.5,mass_kg=10,radius_m=.2,area_m2=.1))
    scene=scenario(req)
    assert scene['event']['catalogue']['eligible']==101
    assert scene['event']['catalogue']['closest'][0]['id']=='100000'
    assert set(scene['next']['event']['parents'])=={'100000','Incoming'}
    assert scene['duration']==pytest.approx(.993,abs=.001)
    assert scene['contacts'][0]['utc']==scene['next']['event']['utc']
    assert scene['contacts'][0]['utc']!=scene['event']['utc']
    out=scenario(dict(req,kind='engines',custom=dict(area_mass=.01)))
    assert set(out['paths'])=={'sgp4','numerical'}
    assert out['paths']['sgp4']['separation_km'][0]<1e-8
    for mode in ('directed','detach'):
        scene=scenario(dict(req,kind=mode,custom=dict(req['custom'],survivor_am=.01,
                       direction=[0,1,0],cone_deg=10,velocity=[0,-1,0])))
        assert scene['event']['catalogue']['eligible']==100
        assert scene['release']['momentum_residual']<1e-6
        assert scene['objects'][scene['release']['law']['resolved']]['id']=='Survivor'
