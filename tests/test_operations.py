"""Controlled engineering checks only."""
import json
from pathlib import Path

import numpy as np
import pytest
from sgp4.api import Satrec
from sgp4.exporter import export_omm, export_tle

from orbital_lab.descent import continue_intact, crossing
from orbital_lab.formats import normalize, COLUMNS
from orbital_lab.scenario import scenario


def example(name):
    return normalize(Path('orbital_lab/web/demos',name+'.json').read_text())


def run(doc):
    return scenario(dict(mode='operations',document=doc,scope='file'))


def test_arrival():
    doc=example('arrival')
    d=run(doc)
    a=d['assessment']
    assert a['contacts']>=1 and len(a['coverage'])==a['contacts']+1
    assert d['duration']==pytest.approx(1,abs=.1)
    assert a['probability'] is None
    assert run(dict(doc,auto=False))['assessment']['contacts']==0
    json.dumps(d,allow_nan=False)


def test_shift():
    doc=example('shift')
    d=run(doc)
    a=d['assessment']
    assert a['deviation_km'][0]==pytest.approx(np.hypot(9,.35))
    assert a['contacts']==0 and len(a['encounters'])==1
    assert len(d['objects'])==2 and d['objects'][0]['id']=='Scout'
    with pytest.raises(ValueError):
        run(dict(doc,id='Unknown'))


def test_entry():
    d=run(example('descent'))
    r,=d['assessment']['entries']
    assert r['t']==pytest.approx(d['duration'])
    assert [v['status'] for v in r['cases']]==['surface']*3
    state=np.array(d['states'][-1][0])*1000
    check=continue_intact(state,r['utc'],r['area_mass'],1.,rtol=1e-9,method='DOP853')
    assert check['seconds']==pytest.approx(r['cases'][1]['seconds'],abs=.05)
    np.testing.assert_allclose(check['point'],r['cases'][1]['point'],atol=.001)
    state[3:]*=-1
    assert crossing(state,.01,0.) is None


def test_gp():
    sat=Satrec.twoline2rv(*json.loads(Path('examples/orbit.json').read_text())['tle'][0])
    sat.intldesg='00001A'
    row=export_omm(sat,'Artificial')
    tle='\n'.join(export_tle(sat))
    for text in [tle,json.dumps(row),'CCSDS_OMM_VERS = 2.0\n'+'\n'.join(f'{k} = {v}' for k,v in row.items()),
                 ','.join(row)+'\n'+','.join(map(str,row.values()))]:
        doc=normalize(text)
        assert doc['kind']=='update' and doc['id']==str(sat.satnum)
        np.testing.assert_allclose(doc['position_km'],sat.sgp4(sat.jdsatepoch,sat.jdsatepochF)[1],atol=.01)
    with pytest.raises(ValueError):
        normalize(tle[:-1]+str((int(tle[-1])+1)%10))


def test_samples():
    rows=['2027-01-01T00:00:00Z 7000 3 0.35 0 7.52 0','2027-01-01T00:00:10Z 6999.6 78.2 .35 -.08 7.52 0']
    csv=','.join(COLUMNS)+'\n'+'\n'.join(r.replace(' ',',') for r in rows)
    oem='CCSDS_OEM_VERS = 2.0\nMETA_START\nCENTER_NAME = EARTH\nREF_FRAME = TEME\nTIME_SYSTEM = UTC\nMETA_STOP\n'+'\n'.join(rows)
    assert normalize(csv)['samples']==normalize(oem)['samples']
    d=run(dict(example('shift'),samples=normalize(csv)['samples']))
    assert d['duration']==10 and d['states'][-1][0][0]==pytest.approx(6999.6)
    for text in [oem.replace('TEME','GCRF'),csv.replace(':10Z',':00Z'),csv.replace('7000','nan')]:
        with pytest.raises(ValueError):
            normalize(text)


def test_cdm():
    msg='CCSDS_CDM_VERS = 1.0\nTCA = 2027-01-01T00:00:00\nOBJECT_DESIGNATOR = A\nOBJECT_DESIGNATOR = B\nMISS_DISTANCE = 42 [m]'
    assert normalize(msg)['miss_m']==42
    with pytest.raises(ValueError):
        normalize(msg.replace('[m]','[km]'))


@pytest.mark.parametrize('bad',[dict(frame='ITRF'),dict(epoch_utc='2027-01-01Z'),dict(mass_kg=-1),dict(kind='invalid')])
def test_bad_state(bad):
    with pytest.raises(ValueError):
        run(dict(example('shift'),**bad))

def test_surviving_sampled_track():
    from orbital_lab.contacts import crossing as make_pair, first_contact, collide
    times=np.arange(0,241,10.)
    samples=np.tile([8000.,0.,0.,0.,7.,0.],(len(times),1))
    samples[:,1]=times*7
    y=np.concatenate([make_pair(times,0),samples[:,None]],axis=1)
    objects=[dict(id=str(i),mass=500.,radius_m=1.,area=.01,ephemeris=i==2) for i in range(3)]
    hit=first_contact(y,times,objects)
    nt,states,bodies,*_=collide(hit,y,times,objects,dict(seed=7,limit=8,energy=200000,density=1.),1)
    assert bodies[-1]['ephemeris']
    np.testing.assert_allclose(states[:,-1,0],8000.)
    np.testing.assert_allclose(states[:,-1,1],7*(nt+hit[0]))
    assert nt[1]==10

def test_staged_tank_cascade():
    doc=example('tank')
    d=run(doc)
    first,second=d['contacts']
    assert first['parents']==['Birch-2','F-015']
    assert second['parents']==['Cedar-3','G1-F-006']
    assert [first['elapsed_s'],second['elapsed_s']]==pytest.approx([180,1080],abs=.01)
    for seg,hit,mass in [(d,first,97.11),(d['next'],second,16.88)]:
        body=next(o for o in seg['objects'] if o['id']==hit['parents'][1])
        assert body['mass']==pytest.approx(mass,abs=.01)
        assert hit['regime']=='catastrophic'
        assert seg['next']['event']['contact_m']==pytest.approx(seg['next']['event']['combined_radius_m'],abs=.005)
    a=d['assessment']
    assert not a['halt']
    assert any(e['id'].startswith('F-') and 180<e['utc']-a['epoch']<1080 for e in a['entries'])
    assert any(e['id'].startswith('G2-') for e in a['entries'])
    assert not scenario(dict(mode='operations',scope='file',document=doc,orbit_only=True))['contacts']
    for target in [1,2]:
        changed=example('tank')
        changed['satellites'][target]['position_km'][0]+=.1
        assert len(run(changed)['contacts'])==target-1
