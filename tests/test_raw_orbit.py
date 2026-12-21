import numpy as np
import pytest
import torch
from research.raw_orbit import elements,encode,position
from research.raw_cv import split

PAIR=["1 23246U 91015G   07200.37494994  .01564912 -17338-4  16004-2 0  2419",
      "2 23246 007.1882 196.1690 1463342 304.5260 042.5172 12.94837920245142"]


def test_units():
    day,i,node,e,arg,M,n,c,b=elements(PAIR)
    assert day==200.37494994 and e==.1463342
    assert np.isclose(c,.01564912*2*np.pi) and np.isclose(b,.0016004)
    assert np.isclose(n,12.9483792*2*np.pi)


def test_no_short_history():
    with pytest.raises(ValueError):
        encode([PAIR]*3,1)


def test_circular_limit():
    state=torch.tensor([[0.,0.,0.,0.,0.,97.,0.,6650.,1.]],dtype=torch.double)
    z=torch.zeros(1,3)
    p=position(state,z)
    torch.testing.assert_close(p,position(state,z,False))
    assert np.isclose(p.norm().item(),6650.)


def test_split_rejects_id_leak():
    with pytest.raises(AssertionError):
        split([dict(group=g,id="42") for g in ("USA193","Collision")],"Collision")


def test_replay():
    import json,csv
    from research.raw_orbit import forecast
    from research.raw_cv import ROOT,collect,reference
    if not (ROOT/"Collision-test.csv").exists():
        pytest.skip("needs local historical study")
    with (ROOT/"Collision-test.csv").open() as f:
        r=next(csv.DictReader(f))
    rec=next(a for a in collect() if (a["id"],a["epoch"],a["h"])==(r["id"],r["epoch"],int(r["h"])))
    pairs=next(a["tle"] for a in json.loads((ROOT.parent/"storm-v1/arcs-2022.json").read_text())
               if a["tle"][-1]==rec["pair"])
    [p]=forecast(pairs,[rec["d"]],ROOT/"Collision.json")
    assert np.isclose(np.linalg.norm(np.asarray(p)-reference(rec)[0]),float(r["selected"]),atol=1e-6)



def test_equatorial_periodic():
    from research.raw_periodic import instantaneous
    p=torch.tensor([[6700.,0.,0.]],dtype=torch.double)
    s=torch.tensor([[0.,0.,0.,0.,0.,97.,0.,6700.,0.]],dtype=torch.double)
    q=instantaneous(p,s)
    assert 6680<q[0,0]<6700 and torch.allclose(q[:,1:],p[:,1:])
