import numpy as np
import pytest
from orbital_lab.scenario import scenario, encode
from orbital_lab.custom import basis


def request(kind, **opts):
    cfg = dict(mode='event', kind=kind, at=0, source=dict(mode='fleet',count=8,hours=1),
               target='SAT-001', seed=4, count=16, mass=1000, hours=1, density=1,
               threshold=2, energy=200000, impactor=1, angle=45, yield_mode='model')
    cfg['custom'] = dict(frame='rtn',mass_kg=15,target_radius_m=.5,radius_m=.2,
                         area_m2=.5,survivor_am=.01,**opts)
    return cfg


@pytest.mark.parametrize('kind',['detach','directed'])
def test_recoil(kind):
    d=scenario(request(kind,velocity=[0,-1,1],direction=[0,1,0],cone_deg=20))
    encode(d)
    n=d['release']['law']['resolved']
    o=d['objects'][:n+1]
    m=np.array([x['mass'] for x in o])
    assert m.sum()==pytest.approx(1000)
    parent=np.array(d['event']['parent_si'])
    dv=np.array(d['states'][0])[:n+1,3:]*1000-parent[3:]
    assert np.linalg.norm(m@dv)<.002
    assert .5*m@(dv**2).sum(1)==pytest.approx(d['release']['kinetic_J'],rel=2e-6)
    assert d['release']['kinetic_J']<=200000
    if kind=='directed':
        assert np.all(dv[:-1]@basis(parent)[:,1]/np.linalg.norm(dv[:-1],axis=1)>=np.cos(np.deg2rad(20))-1e-6)
    else:
        np.testing.assert_allclose(dv[0]@basis(parent),[0,-1,1],atol=1e-6)


def test_controlled_injection_and_miss():
    req=request('incoming',position=[0,.1,0],velocity=[0,-100,0])
    hit=scenario(req)
    encode(hit)
    assert .98<hit['duration']<1
    assert set(hit['next']['event']['parents'])=={'Incoming','SAT-001'}
    assert hit['next']['event']['contact_m']==pytest.approx(.7,abs=1e-5)
    assert hit['contacts'][0]['elapsed_s']==hit['duration']
    assert hit['contacts'][0]['resolved']==hit['next']['release']['law']['resolved']
    req['custom']['position'][2]=.05
    miss=scenario(req)
    assert not miss.get('next')
    assert miss['contacts']==[]
    assert miss['hits'][0]['km']==pytest.approx(.05,abs=.001)
    req['source']['auto']=False
    req['custom']['position'][2]=0
    assert not scenario(req).get('next')


def test_inertial_and_engine():
    cfg=request('incoming',position=[7000,0,0],velocity=[0,7500,100])
    cfg['custom']['frame']='inertial'
    np.testing.assert_allclose(scenario(cfg)['states'][0][0],[7000,0,0,0,7.5,.1])
    cfg=request('engines',area_mass=.01)
    cfg['at']=1.5
    f=scenario(cfg)
    assert list(f['paths'])==['numerical']
    encode(f)
    cfg.update(source=dict(mode='tracked',count=8,hours=1))
    cfg['target']=scenario(cfg['source'])['objects'][0]['id']
    f=scenario(cfg)
    assert set(f['paths'])=={'numerical','shared','regression','sgp4','least_squares'}
    assert len(f['paths']['shared']['states'])==61
    encode(f)


def test_vector_impact():
    d=scenario(request('collision',velocity=[300,400,0]))
    assert d['event']['collision']['relative_m_s']==pytest.approx(500)
    assert d['release']['kinetic_J']<=.5*1000/1001*500**2+1e-6


@pytest.mark.parametrize('kind,values',[
    ('incoming',dict(position=[0,0,0],velocity=[0,0,1])),
    ('incoming',dict(position=[1,2,3],velocity=[1,float('nan'),1])),
    ('detach',dict(velocity=[0,1000,0])),
    ('directed',dict(direction=[0,0,0],cone_deg=10)),
    ('collision',dict(velocity=[0,0,0]))])
def test_bad_inputs(kind,values):
    with pytest.raises(ValueError):
        scenario(request(kind,**values))


def test_fast_entry_boundary_and_remaining_cascade():
    from orbital_lab.fragmentation import R
    cfg=request('incoming',position=[1,0,0],velocity=[-35000,0,0])
    d=scenario(cfg)
    assert d['duration']==pytest.approx(.9993/35,abs=.00001)
    assert d['next']['duration']==pytest.approx(3600-d['duration'])
    cfg['source']['auto']=False
    d=scenario(cfg)
    assert 0<d['duration']<60
    assert np.linalg.norm(d['states'][-1][0][:3])*1000==pytest.approx(R+120000,abs=1)
    assert d['hits'][0]['km']<.001
    encode(d)


def test_uncertainty_and_comparison_passes():
    cfg=request('incoming',position=[0,.1,.1],velocity=[0,-10,0],position_sigma_m=1,velocity_sigma_m_s=.01)
    d=scenario(cfg)
    a=d['release']['sensitivity']
    assert a['samples']==12 and a['max_offset_km'][0]==pytest.approx(.001)
    assert a['times_s'][-1]==3600 and a['max_offset_km'][-1]>.001
    cfg['custom']['position'][2]=0
    hit=scenario(cfg)
    assert hit['release']['sensitivity']['times_s'][-1]<=hit['duration']
    cfg=request('engines',area_mass=.01)
    cfg['source']['geometry']='miss'
    out=scenario(cfg)
    assert out['paths']['numerical']['passes'][0]['id']=='SAT-002'
    assert out['paths']['numerical']['passes'][0]['km']==pytest.approx(.05,abs=.001)
