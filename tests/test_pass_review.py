import numpy as np
import pytest
from research.pass_contact import crossing
from research.pass_review import direct_pass,review
from research.pass_refresh import refreshed_screen
from research.pass_score import metrics,lookup

PAIR=('1 00005U 58002B   00179.78495062  .00000023  00000-0  28098-4 0  4753',
      '2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.82419157413667')
T=float(np.datetime64('2000-06-28T00:00:00','s').astype(int))


def test_receipt_and_epoch():
    records={'5':[(PAIR,T-1),(('invalid','delayed'),T+1)],'6':[]}
    screen=refreshed_screen(records,T,[T+1,T+61],5)
    assert screen['ids']==['5'] and screen['ledger']['6']['status']=='unavailable'
    assert screen['states'].shape==(2,1,6)
    assert not refreshed_screen({'5':[(PAIR,T+1)]},T,[T+1,T+61],5)['ids']
    assert not refreshed_screen({'5':[(PAIR,0)]},1,[2,3],5)['ids']
    with pytest.raises(ValueError):
        refreshed_screen({'5':[(PAIR,None)]},T,[T+1,T+61],5)
    with pytest.raises(ValueError):
        refreshed_screen({'6':[(PAIR,None)]},T,[T+1,T+61],5,epoch_proxy=True)
    with pytest.raises(ValueError):
        refreshed_screen({},T,[T,T+61],5)


def test_conflict_and_pair():
    alt=(PAIR[0],PAIR[1].replace('19.3264','19.3265'))
    records={'5':[(PAIR,T),(alt,T)]}
    assert refreshed_screen(records,T,[T+1,T+61],5)['ledger']['5']['status']=='conflicting_epoch'
    twin=tuple(line.replace('00005','00006') for line in PAIR)
    r=refreshed_screen({'5':[(PAIR,T)],'6':[(twin,T)]},T,[T+1,T+61],5)
    assert r['alerts'][0]['pair']==('6','5')
    assert r['alerts'][0]['utc_s']>=T+1


def test_review_preserves_two_times():
    a=dict(i=1,j=0,km=2,t=3,edge=False)
    b=dict(i=0,j=1,km=1,t=9,edge=False)
    c=dict(i=2,j=1,km=.5,t=4,edge=False)
    assert review([a],[b,c],2)==[dict(primary=a,secondary=b),dict(secondary=c)]
    assert review([a],[b,c],.9)==[dict(secondary=c)]
    d=metrics(lookup([a,c],2),lookup([a],2),[True,True,False])
    assert d['miss']==d['missed_invalid']==d['hits']==1


def test_direct_tca_and_boundary():
    f=lambda t:np.array([.01*(t-29),.001,0])
    result=direct_pass(f,20,0,60,15)
    assert result['t']==pytest.approx(29,abs=1e-5)
    assert result['km']==pytest.approx(.001)
    assert direct_pass(f,10,0,60,5)['edge']
    with pytest.raises(ValueError):
        direct_pass(lambda t:np.full(3,np.nan),10,0,60,5)


def test_injected_central_crossing():
    v=np.array([2.,0,0])
    assert crossing(np.zeros(3),v,30)==(0,0)
    assert crossing(np.array([2.,.002,0]),v,30)==(.002,-1)
    assert crossing(np.array([62.,0,0]),v,30)==(2,-30)
    with pytest.raises(ValueError):
        crossing(v,np.zeros(3),30)
