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
