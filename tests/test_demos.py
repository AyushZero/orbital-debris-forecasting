import json

import numpy as np
import pytest

from orbital_lab.server import calculate,STATIC,WEB
from orbital_lab.scenario import scenario


def load(name):
    path,_=STATIC[f'/demos/{name}.json']
    return json.loads((WEB/path).read_text(encoding='utf8'))


def run(doc,only=False):
    return json.loads(calculate('/run',dict(mode='demo',document=doc,orbit_only=only)))


def test_entry_and_offset():
    doc=load('entry')
    a=run(doc)
    assert a['contacts'][0]['elapsed_s']==pytest.approx(4,abs=.01)
    assert a['contacts'][0]['utc'].startswith('2027-01-01T00:00:03.')
    assert a['contacts'][0]['regime']=='catastrophic'
    assert a['next']['release']['law']['resolved']==48
    assert a==run(doc)
    b=run(load('flyby'))
    assert not b['contacts']
    assert b['hits'][0]['km']==pytest.approx(.1,abs=.0001)
    base=run(doc,True)
    assert len(base['objects'])==2 and 'event' not in base
    np.testing.assert_allclose(base['states'][0][0],a['states'][0][1])
    assert run(dict(doc,auto=False))['hits'][0]['km']<.001


def test_states_and_releases():
    orbit=run(load('orbit'))
    assert orbit['states'][0][0]==[7000,0,0,0,5.4,5.3]
    assert orbit['objects'][0]['area']==pytest.approx(3/450)
    for name in ('panel','cone'):
        d=run(load(name))
        assert d['release']['momentum_residual']<1e-7
        assert d['release']['fragment_kg']+d['release']['residual_kg']==pytest.approx(900)
        assert d['objects'][-1]['id']=='Aurora-2'
        assert scenario(d['config'])['states']==d['states']
    doc=load('panel')
    doc['event']=dict(kind='collision',target='Aurora-1',mass_kg=1,frame='rtn',velocity=[1200,0,0])
    assert run(doc)['event']['collision']['forced']


@pytest.mark.parametrize('change',[
    {'format':'old'},{'satellites':[]},{'epoch_utc':'wrong'},{'hours':30},{'path':'private'},
    {'event':{'kind':'incoming'}},{'energy_j':-1},{'auto':1},{'fragment_cap':900}])
def test_invalid_demo(change):
    with pytest.raises(ValueError):
        run(dict(load('panel'),**change))


@pytest.mark.parametrize('change',[{'id':'<script>'},{'id':'aurora-2'},{'mass_kg':-3},
    {'radius_m':0},{'velocity_km_s':[2,3,4]},{'area_m2':float('nan')}])
def test_invalid_satellite(change):
    doc=load('entry')
    doc['satellites'][0].update(change)
    with pytest.raises(ValueError):
        run(doc)
