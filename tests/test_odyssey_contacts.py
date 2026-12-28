import numpy as np
import pytest
import torch

from orbital_lab.contacts import first_contact,entry
from orbital_lab.fragmentation import yield_law,release
from orbital_lab.scenario import scenario,encode,learned_extension
from orbital_lab.followup import predict


def test_yield_regimes_and_finite_packet():
    low=yield_law(1000,1,1000)
    high=yield_law(1000,1,10000)
    explosion=yield_law(1000,scale=.5)
    assert low['regime']=='partial' and low['effective_kg']==1
    assert high['regime']=='catastrophic' and high['effective_kg']==1001
    assert yield_law(1000,20,2000)['regime']=='catastrophic'
    assert explosion['expected']==pytest.approx(3*(.11**-1.6-2**-1.6))
    packets=[release(8,32,1000,1e8,law=l) for l in [explosion,high]]
    assert not np.array_equal(packets[0][1],packets[1][1])
    for m,l,a,v,meta in packets:
        assert len(m)<=32 and meta['residual_kg']+m.sum()==pytest.approx(1000)
        assert meta['kinetic_J']<=1e8 and np.linalg.norm(m@v)<1e-7
        assert np.all((l>=.11)&(l<=2))
    assert release(7,32,1000,100,law=yield_law(1000,.01,10))[-1]['law']['resolved']==0


def test_first_entry_not_later_deeper_minimum():
    a=np.array([-1.,0,0,1,0,0])
    b=np.array([1.,0,0,1,0,0])
    assert entry(a,b,2.,.001)==pytest.approx(.4995)
    a[1]=b[1]=.001
    assert entry(a,b,2.,.001)==pytest.approx(.5)
    a[1]=b[1]=.00101
    assert entry(a,b,2.,.001) is None
    y=np.zeros((3,2,6))
    y[:,0,0]=[-1,1,-1]
    y[0,0,3]=1
    bodies=[dict(radius_m=.5),dict(radius_m=.5)]
    assert first_contact(y,np.array([0,2,4]),bodies)[0]<2
    for body in bodies:body.update(group=1,ready=3.5)
    assert first_contact(y,np.array([0,2,4]),bodies) is None


def test_contact_clock_refinement_and_miss():
    from orbital_lab.contacts import crossing
    bodies=[dict(radius_m=.5),dict(radius_m=.5)]
    clocks=[]
    for spacing in (60,23,10,3):
        grid=np.arange(0.,301.,spacing)
        clocks.append(first_contact(crossing(grid,0.),grid,bodies)[0])
        assert first_contact(crossing(grid,50.),grid,bodies) is None
    assert np.ptp(clocks)<1e-5


def test_contact_budget_halts_at_next_intersection(monkeypatch):
    from orbital_lab import scenario as lab
    monkeypatch.setattr(lab,'MAX_EVENTS',1)
    d=lab.scenario(dict(mode='fleet',count=8,hours=1,geometry='cascade'))
    assert 'halt' in d['next'] and 'next' not in d['next']
    assert d['next']['duration']==pytest.approx(300,abs=.01)


def test_independent_screen_and_contact():
    c=dict(mode='fleet',count=8,hours=1,geometry='miss',threshold=100)
    d=scenario(c)
    assert 'next' not in d and d['hits'][0]['km']==pytest.approx(.05,abs=1e-5)
    off=scenario(dict(c,geometry='crossing',auto=False))
    assert 'next' not in off and off['hits'][0]['km']<.0001
    on=scenario(dict(c,geometry='crossing',threshold=.01))
    assert on['duration']==pytest.approx(120-1/1317.423,abs=1e-5)
    assert on['next']['event']['contact_m']==pytest.approx(1.,abs=1e-6)


def test_two_generation_chain_conserves_momentum_and_time():
    d=scenario(dict(mode='fleet',count=8,hours=1,geometry='cascade'))
    assert encode(d)==encode(scenario(d['config']))
    total=d['duration']
    for generation in (1,2):
        old=d
        d=old['next']
        total+=d['duration']
        e=d['event']; b=d['release']
        assert e['generation']==generation
        if generation==2:assert any(i.startswith('G1-') for i in e['parents'])
        assert e['contact_m']==pytest.approx(e['combined_radius_m'],abs=1e-5)
        old_mass={o['id']:o['mass'] for o in old['objects']}
        ids=[o['id'] for o in d['objects']]
        assert not set(e['parents']).intersection(ids) and len(ids)==len(set(ids))
        m,n=[old_mass[k] for k in e['parents']]
        assert b['mass_kg']==pytest.approx(m+n)
        assert b['kinetic_J']<=e['collision']['available_J']+1e-5
        before=m*np.array(e['parent_si'][3:])+n*np.array(e['projectile_si'][3:])
        resolved=b['law']['resolved']
        v=np.array(d['states'][0][:resolved])[:,3:]*1000
        after=np.array([o['mass'] for o in d['objects'][:resolved]])@v+b['residual_kg']*np.array(e['center_si'][3:])
        np.testing.assert_allclose(after,before,rtol=0,atol=.002)
    assert total==pytest.approx(3600)
    assert 'next' not in d


def test_partial_impact_bulk_remnant():
    src=scenario(dict(mode='fleet',count=8,hours=1))
    params=dict(mode='event',source=src['config'],kind='collision',target='SAT-001',
                seed=1,count=48,hours=1,density=1,threshold=2,energy=2e5,mass=1000,
                angle=.1,impactor=.01,at=20,yield_mode='model')
    d=scenario(params)
    assert d['release']['law']['regime']=='partial'
    assert d['release']['law']['resolved']==0
    assert d['objects'][0]['remnant'] and d['objects'][0]['mass']==pytest.approx(1000.01)
    assert not d['trends']['release'][0][1]
    encode(d)


def test_causal_learned_paths():
    torch.set_num_threads(1)
    with pytest.raises(ValueError):predict(np.zeros((7,25,6)),['fengyun'])
    with pytest.raises(ValueError):predict(np.full((8,25,6),np.nan),['fengyun'])
    r=learned_extension(dict(root=dict(mode='synthetic',count=12,hours=1),depth=0,id='F-002'))
    assert len(r['folds'])==3 and max(r['fit_rms_km'])<2
    assert 'inclination' in r['clipped_names']['fengyun']
    assert set(r['states'])=={'shared','regression','sgp4','least_squares','numerical'}
    for name,values in r['states'].items():
        s=np.asarray(values)
        assert s.shape==(1441,6) and np.isfinite(s).all()
        if name!='numerical':
            ref=np.asarray(r['states']['numerical'])
            np.testing.assert_allclose(np.linalg.norm((s-ref)[::60,:3],axis=1),r['discrepancy_km'][name])
    assert r['discrepancy_km']['shared']!=r['discrepancy_km']['sgp4']
    encode(r)


def test_consumed_child_cannot_be_extended():
    c=dict(mode='fleet',count=8,hours=1,geometry='cascade')
    second=scenario(c)['next']['next']
    child=next(i for i in second['event']['parents'] if i.startswith('G1-'))
    with pytest.raises(ValueError,match='consumed'):
        learned_extension(dict(root=c,depth=1,id=child))
