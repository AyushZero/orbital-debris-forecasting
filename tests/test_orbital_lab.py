import json
import numpy as np
import pytest
import torch
from orbital_lab.engine import tracked,MODELS,records,DAY
from orbital_lab.fragmentation import release,calibration,simulate,orbit,integrate,R,MU
from orbital_lab.conjunction import screen,refine,sensitivity,fixture,interpolate
from orbital_lab.scenario import scenario,encode,settings
from research.encounter import validate,nominal

def test_budget_and_proxy():
    for seed in (7,88,123):
        m,l,area,dv,r=release(seed,64,1000,30000,'fengyun')
        assert (l>=.11).all() and (l<=2.).all()
        np.testing.assert_allclose(m*area,.556945*l**2.0047077)
        assert r['residual_kg']>=0 and np.isclose(r['residual_kg']+sum(m),1000.)
        np.testing.assert_allclose(m@dv,0,atol=1e-9)
        assert r['kinetic_J']<=30000*(1+1e-12)
        assert r['actual_iqr']<=calibration('fengyun')['fit_iqr']*(1+1e-12)
        if not r['energy_limited']:assert np.isclose(r['actual_iqr'],r['target']['fit_iqr'])
        np.testing.assert_array_equal(dv,release(seed,64,1000,30000,'fengyun')[3])
    with pytest.raises(ValueError):release(5,64,1e-8,1)

def test_tca_interior_and_invalid():
    t=np.array([0.,60.])
    y=np.zeros((2,2,6))
    y[:,1,0]=[-30,30]
    y[:,1,1]=.001
    y[:,1,3]=1.
    a,=screen(y,t,.01)
    assert a['t']==30 and np.isclose(a['km'],.001) and not a['edge']
    assert not screen(y,t,.0009)
    y[1,1]=np.nan
    assert not screen(y,t,100)
    with pytest.raises(ValueError):screen(y,t[::-1],10)

def test_shortlist_vs_all_segments():
    rng=np.random.default_rng(17)
    y=rng.normal(size=(7,8,6))
    t=np.arange(7.)
    got={(r['i'],r['j']):r['km'] for r in screen(y,t,.8)}
    expected={}
    for i in range(8):
        for j in range(i):
            d=y[:,i]-y[:,j]
            best=min(refine(a,b,1.)[0] for a,b in zip(d,d[1:]))
            if best<=.8:expected[i,j]=best
    assert got==pytest.approx(expected)

def test_hermite_and_sensitivity():
    a=np.array([-90.,.001,0.,1.,0.,0.])
    y=np.stack([a+np.array([60*j,0,0,0,0,0]) for j in range(4)])
    np.testing.assert_allclose(interpolate(y[1],y[2],60,.5),[0,.001,0,1,0,0])
    c=dict(seed=7,relative=y.tolist(),fraction=.5,radius=1.,sigma=1.)
    result=sensitivity(c)
    from scipy.stats import ncx2
    assert abs(result['probability']-ncx2.cdf(1.,2,1.))<.01
    assert result['bound_m']<1e-10
    with pytest.raises(ValueError):sensitivity(dict(c,sigma=0))

def test_conditional_edge():
    result=nominal(*validate(fixture(edge=True)))
    assert 'window_edge' in result['plane_warnings']
    with pytest.raises(ValueError):fixture(correlation=1.)
    bad=fixture()
    bad['covariance'][0][0]=-1
    with pytest.raises(ValueError):validate(bad)

def test_density_and_absorbing_exit():
    y=np.stack([orbit(400),orbit(400),orbit(125)])
    y[-1,3]=-150.
    states=integrate(y,np.array([.005,.1,.1]),np.arange(0,7201,60.),np.log(np.full(41,1e-11)),10.)
    def energy(s):
        return np.sum(s[:,3:]**2,axis=1)/2-MU/np.linalg.norm(s[:,:3],axis=1)
    assert energy(states[-1])[1]<energy(states[-1])[0]
    assert np.isnan(states[1:,2]).all()

def test_development_clock_and_models():
    torch.set_num_threads(1)
    p,t,_=tracked('cosmos1408',12,45)
    assert p.ids==tracked('cosmos1408',12,45)[0].ids
    for m in MODELS:
        z=p.at(m,[t,t+60])
        assert z.shape==(2,12,6)
        np.testing.assert_allclose(z[1],p.at(m,[t+60])[0],atol=1e-7)
        with pytest.raises(ValueError):p.at(m,[t-2*DAY])
    with pytest.raises(ValueError):records('other')

def test_roundtrip_and_restricted_config():
    for c in [dict(mode='other'),dict(hours=-1),dict(density=float('nan')),dict(path='file'),dict(count=20.3)]:
        with pytest.raises(ValueError):settings(c)
    for mode in ['tracked','synthetic','encounter']:
        data=scenario(dict(mode=mode,count=12,hours=1))
        stored=json.loads(encode(data))
        assert len(stored['states'])==1+stored['duration']/stored['step']
        assert encode(data)==encode(scenario(stored['config']))
        assert ('risk' in stored)==(mode=='encounter')
        if mode=='synthetic':assert all(r['t']>=600 for r in data['hits'])

def test_exported_models_and_benchmarks():
    from orbital_lab.engine import PORTABLE,PARENTS
    from orbital_lab.scenario import benchmark
    import pandas as pd
    archived=pd.read_csv('examples/research_r/errors.csv')
    for parent in PARENTS:
        selected=archived[(archived.panel=='sync')&(archived.cloud==parent)]
        for row in benchmark(parent):
            group=selected[selected.h==row['h']]
            assert row['n']==len(group)
            for name in MODELS:
                assert row[name]==pytest.approx(group[name].median())
        p,t,_=tracked(parent,8,7)
        for name in MODELS:
            assert np.isfinite(p.at(name,[t])).all()
        assert all(str(i).startswith('DEMO-')==PORTABLE for i in p.ids)
    assert scenario(dict(count=8,hours=1)).get('artificial',False)==PORTABLE

def event_input(source,kind='breakup'):
    return dict(mode='event',source=source['config'],target=source['objects'][2]['id'],
                at=75.25,kind=kind,count=12,seed=7,energy=200000,impactor=10,
                angle=45,mass=1000,hours=1,density=1,threshold=2)

@pytest.mark.parametrize('mode',['fleet','tracked'])
@pytest.mark.parametrize('kind',['breakup','collision'])
def test_live_event(mode,kind):
    src=scenario(dict(mode=mode,count=8,hours=1))
    c=event_input(src,kind)
    d=scenario(c)
    assert encode(d)==encode(scenario(d['config']))
    assert len(d['objects'])==19 and c['target'] not in [r['id'] for r in d['objects']]
    parent=interpolate(np.array(src['states'][1][2]),np.array(src['states'][2][2]),60,15.25/60)*1000
    np.testing.assert_allclose(d['event']['parent_si'],parent,rtol=0,atol=1e-7)
    y=np.array(d['states'][0][:12])*1000
    np.testing.assert_allclose(y[:,:3],np.tile(parent[:3],(12,1)),rtol=0,atol=1e-6)
    m=np.array([o['mass'] for o in d['objects'][:12]])
    b=d['release']
    v=np.array(d['event']['center_si'][3:])
    momentum=parent[3:]*1000
    if kind=='collision':
        q=d['event']['collision']
        momentum+=np.array(q['projectile_m_s'])*10
        assert b['kinetic_J']<=q['available_J']+1e-5
        assert q['relative_m_s']==pytest.approx(2*np.linalg.norm(parent[3:])*np.sin(np.pi/8))
    np.testing.assert_allclose(m@y[:,3:]+b['residual_kg']*v,momentum,rtol=0,atol=.001)
    assert d['trends']['release'][0][1]==12 and d['trends']['release'][1][5]>0
    assert all(h['i']>=12 or h['t']>=600 for h in d['hits'])
    assert d['rotation']==pytest.approx(src['rotation']+75.25*7.292115e-5)

def test_live_event_guards():
    c=event_input(scenario(dict(mode='fleet',count=8,hours=1)))
    for bad in [dict(target='missing'),dict(angle=0),dict(at=3601),dict(source=c),dict(kind='other')]:
        with pytest.raises(ValueError):scenario(dict(c,**bad))
    t=np.arange(0,720,60.)
    y=np.zeros((len(t),3,6))
    hits=screen(y,t,1,600,siblings=2)
    assert { (r['i'],r['j']):r['t'] for r in hits}=={(1,0):600,(2,0):0,(2,1):0}
