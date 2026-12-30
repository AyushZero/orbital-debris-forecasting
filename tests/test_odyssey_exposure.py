import json
import numpy as np
import pytest
from orbital_lab import exposure as xp
from orbital_lab.engine import EVIDENCE,PORTABLE
from orbital_lab.fragmentation import release
from orbital_lab.server import calculate
from orbital_lab.scenario import settings

def test_request_validation():
    for change in (dict(count=97),dict(seed=-1),dict(parent='other'),dict(mode='fleet'),dict(count=True)):
        with pytest.raises(ValueError):
            calculate('/exposure',dict({'parent':'iridium','seed':22,'count':8},**change))

def test_scenario_and_exposure():
    payload=dict(parent='cosmos1408',seed=7,count=16)
    a=json.loads(calculate('/exposure',payload))
    b=json.loads(calculate('/run',dict(mode='tracked',hours=1,**payload)))
    assert a['ids']==[r['id'] for r in b['objects']]
    assert a['artificial']==PORTABLE
    assert len(a['probes'])==192
    for row in a['horizons'].values():
        if PORTABLE:assert row['survival'] is None and row['remaining_paths'] is None
        if row['remaining_paths'] is not None:
            assert len(row['remaining_paths'])==7
            assert all(0<=x<=16 for x in row['remaining_paths'])
        assert set(row['models'])==set(xp.METHODS)
        common=set(a['ids'])
        for d in row['models'].values():
            common.difference_update(d['excluded'])
            assert d['valid']+len(d['excluded'])==16
            for kind in ('mixed','fixed'):
                for group in ('supported','common'):
                    block=d[group]
                    if block is None:continue
                    v=np.asarray(block[kind])
                    assert v.shape==(192,3) and np.all(v>=0) and np.all(np.diff(v,axis=1)>=-1e-12)
                    if row['survival'] is not None:assert np.all(block[kind+'_survival']<=v+1e-12)
                    if kind=='mixed':assert np.all(np.ptp(v.reshape(48,4,3),axis=1)<1e-12)
        assert common==set(row['common_ids']) and len(common)==row['common']

def test_empty_support():
    y=np.zeros((2,3,6))
    y[:,:,0]=6800
    y[:,:,4]=7.6
    y[1,0,0]=np.nan
    y[0,1,4]=20.
    assert xp.supported(y).tolist()==[False,False,True]
    assert xp.aggregate({},np.zeros(2,bool),None) is None

@pytest.mark.parametrize('group',list(EVIDENCE['transfer']))
def test_transfer(group):
    tag='transfer:'+group
    settings(dict(mode='synthetic',calibration=tag))
    with pytest.raises(ValueError):settings(dict(mode='tracked',calibration=tag))
    m,_,_,v,info=release(17,32,2000,1e12,tag)
    base=release(17,32,2000,1e12)[3]
    np.testing.assert_allclose(v,base*EVIDENCE['transfer'][group])
    assert info['transfer']['excluded']==group
    np.testing.assert_allclose(m@v,0,atol=1e-9)
    cap=release(17,32,2000,1,tag)[4]
    assert cap['energy_limited'] and cap['kinetic_J']<=1+1e-9
