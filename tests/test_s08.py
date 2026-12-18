import numpy as np
from research.s08_fit import forward
from research.s08_prefix import donors,conditional,decide,orbit


def fixture(k,t=0,scale=1.,cloud="a",status="ok"):
    return dict(id=k,origin=10.,available=t,cloud=cloud,area=.1,info=dict(status=status),
                J=np.eye(3).tolist(),b=[0.,0.,0.],neutral=[0.,0.,0.],neutral_status="ok",
                individual=[0.,0.,scale-1],state=[0.,0.,0.])


def test_clock_and_fallback():
    x = fixture(1)
    peers = [x,fixture(2,11),fixture(3,10,.3),fixture(4,1,1.6),fixture(5,2,.5),
             fixture(6,1,cloud="b"),fixture(7,1,status="angle")]
    assert [q["id"] for q in donors(x,peers)]==[3,4,5]
    assert decide(x,peers)["ratio"]==.5
    assert decide(x,peers[:4])["ratio"]==1.
    assert forward([dict(id=2,epoch=9.)],[x])
    assert not forward([dict(id=2,epoch=10.)],[x])


def test_conditional_ridge_identity():
    x = fixture(1)
    rng = np.random.default_rng(82)
    J = rng.normal(size=(22,3))*[1.,100.,1e4]
    b = rng.normal(size=22)*10000
    x.update(J=J,b=b)
    solution = orbit.solve(J,b,.1,[0,1,2])
    np.testing.assert_allclose(conditional(x,1+solution[2]),solution,atol=1e-6)
    np.testing.assert_allclose(conditional(x,1),orbit.solve(J,b,.1,[0,1]))
    assert conditional(x,10)[2]==1.
    assert conditional(x,.01)[2]==-.9
    np.testing.assert_array_equal(conditional(fixture(1,status="angle"),.2),np.zeros(3))


def test_calendar_weeks_keep_collision_clouds_together():
    from research.s08_report import weeks
    from debris.prepare import DAY
    # Two common weeks with differing group sizes, constant paired shift.
    times = [np.array([5.,6.,14.])*DAY,np.array([5.,14.,15.,16.])*DAY]
    data = [np.column_stack((t,t+5)) for t in times]
    n,valid,ci = weeks(data,times)
    assert n==2 and valid==10000
    np.testing.assert_allclose(ci,5.)
    n,valid,ci = weeks(data[:1],[np.ones(3)])
    assert n==1 and ci is None


def test_new_order_is_independent_of_archive_label():
    from research.s08_extra import order
    from research.extension import rank
    ids = [str(i) for i in range(32)]
    assert sorted(ids,key=order)!=sorted(ids,key=rank)
    assert sorted(ids,key=order)==sorted(ids[::-1],key=order)
