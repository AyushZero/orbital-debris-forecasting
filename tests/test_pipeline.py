import csv
import json
import numpy as np
import pytest
import torch
from scipy.integrate import solve_ivp
from debris import run, prepare
from debris.model import Hybrid, cartesian, elements, MU, R, J2
from debris.environment import drivers, environment
from debris.esa import probability, covariance, log_probability
from debris.report import report

T = prepare.utc("2021-12-01")
DAY = prepare.DAY
D = int(T/DAY)
WEATHER = {i:[120,5]+list(range(8)) for i in range(D-90,D+201)}
X = torch.tensor([6800000.,0.,0.,0.,-1000.,7600.],dtype=torch.float64)


def test_weather_fill_uses_only_recent_observed_flux(tmp_path):
    path = tmp_path/"gfz.txt"
    path.write_text("".join(
        f"2021 12 {day:02d} 0 0 0 0 "+"2 "*8+"7 "*8+f"{day} 50 {flux} 131 2\n"
        for day, flux in enumerate((130, -1, -1, -1, 200), 1)
    ))
    fills = {}
    weather = prepare.weather(path, fills)
    assert fills == {D+1:D, D+2:D}
    assert weather[D+2][:2] == [130, 3]
    assert D+3 not in weather
    assert weather[D+4][0] == 200


def test_mee_and_j2():
    assert torch.allclose(cartesian(elements(X)),X,atol=1e-8)
    def rhs(t,x):
        r = x[:3]
        d = np.linalg.norm(r)
        acc = -MU*r/d**3 + 1.5*J2*MU*R**2*r/d**5*(5*(r[2]/d)**2-np.array([1,1,3]))
        return np.r_[x[3:],acc]
    ref = solve_ivp(rhs,(0,5700),X.numpy(),method="DOP853",rtol=1e-12,atol=1e-10).y[:3,-1]
    net = Hybrid("fixed",{"j2"})
    pred = next(net.propagate(X,None,.02,[5700],step=30))
    assert np.linalg.norm(pred[:3].numpy()-ref) < 1.


def test_weather_no_future():
    altered = {k:([200,100]+[8]*8 if k>=D else v) for k,v in WEATHER.items()}
    assert drivers(WEATHER,T+DAY,T,"persistence") == drivers(altered,T+DAY,T,"persistence")
    assert drivers(WEATHER,T+DAY,T,"observed") != drivers(altered,T+DAY,T,"observed")


def test_gradient_and_restart():
    env = environment(WEATHER,T,1200,1.7,"persistence")
    model = Hybrid("joint")
    prefix = torch.randn(5,4,dtype=torch.float64)
    area,_ = model.area(prefix)
    assert area.item()==.02
    fixed = Hybrid("fixed")
    a,b = list(model.propagate(X,env,area,[600,1200]))
    z = next(fixed.propagate(X,env,.02,[1200],start=0))
    assert torch.equal(b,z)
    resumed = next(fixed.propagate(a.detach(),env,.02,[1200],start=600))
    assert torch.allclose(z,resumed,atol=1e-7,rtol=1e-12)
    b[1].backward()
    for layer in (model.readout,model.density):
        grad = layer[-1].weight.grad
        assert torch.isfinite(grad).all() and grad.abs().sum()>0
    with torch.no_grad():
        model.readout[-1].weight.fill_(.3)
        assert torch.allclose(model.area(prefix)[0],model.area(prefix.flip(0))[0])


def test_risk():
    assert probability(np.zeros(3),np.array([1.,0,0]),np.eye(3),1.) == pytest.approx(1-np.exp(-.5))
    far = log_probability(np.array([0.,70.,0.]),np.array([1.,0,0]),np.eye(3),1.)
    assert -2460 < far < -2380
    with pytest.raises(ValueError):
        probability(np.zeros(3),np.zeros(3),np.eye(3),1.)
    row = dict(sigma_r=1,sigma_t=2,sigma_n=3,ct_r=.1,cn_t=.2,cn_r=0)
    assert covariance(row,"")[1,2] == pytest.approx(1.2)


def test_prepare(tmp_path):
    raw = tmp_path/"raw"
    raw.mkdir()
    (raw/"members.csv").write_text("NORAD_CAT_ID,cloud\n12345,cosmos1408\n")
    (raw/"gfz.txt").write_text("2021 12 01 0 0 0 0 "+"2 "*8+"7 "*8+"7 50 130 131 2\n")
    row = dict(NORAD_CAT_ID="12345",OBJECT_TYPE="DEBRIS",OBJECT_ID="2021-001A",
               CLASSIFICATION_TYPE="U",EPHEMERIS_TYPE=0,ELEMENT_SET_NO=2,REV_AT_EPOCH=5,
               EPOCH="2021-12-01T00:00:00",ARG_OF_PERICENTER=1,BSTAR=.0001,
               ECCENTRICITY=.001,INCLINATION=97,MEAN_ANOMALY=20,MEAN_MOTION_DDOT=0,
               MEAN_MOTION_DOT=0,MEAN_MOTION=15,RA_OF_ASC_NODE=15)
    with (raw/"gp.csv").open("w",newline="") as f:
        w = csv.DictWriter(f,fieldnames=list(row))
        w.writeheader()
        w.writerows([row,row])
    clean = tmp_path/"clean"
    prepare.prepare(raw,clean)
    x = np.load(clean/"12345.npy")
    assert x.shape==(1,8) and 6.5e6 < np.linalg.norm(x[0,1:4]) < 8e6
    assert json.loads((clean/"counts.json").read_text())["duplicate"]==1
    assert prepare.weather(raw/"gfz.txt")[D][:2]==[130,7]


def test_pilot(tmp_path,monkeypatch):
    # Compress only the forecast labels to 12 minutes. Real optimizer, MSIS and integrator.
    monkeypatch.setattr(run,"matches",lambda track,i: iter([(30,i+1)]))
    ids = dict(zip("1234",prepare.DATES))
    prepare.atomic(tmp_path/"index.json",ids)
    prepare.atomic(tmp_path/"weather.json",WEATHER)
    track = np.array([[T+t,*X.tolist(),.0001] for t in (0,4*DAY,14*DAY,14*DAY+720)])
    for key in ids:
        np.save(tmp_path/f"{key}.npy",track)
    from debris.audit import audit
    assert audit(tmp_path)["iridium"]["tracks_with_arcs_12h"]==1
    info = run.prefix(track)
    assert info[0]==2
    track[-1,1] *= 2
    assert torch.equal(info[1],run.prefix(track)[1])
    root = tmp_path/"results"
    for variant in ("fixed","density"):
        args = run.parser().parse_args(["--model",variant,"--epochs","1","--step","20"])
        run.run(args,tmp_path,root)
    folder = root/"pilot/cosmos1408/seed0"
    summary = report(folder)
    assert summary["metrics"]["30"]["density"]["pairs"]==1
    assert summary["metrics"]["90"]["fixed"]["pairs"]==0
    assert json.loads((folder/"density/complete.json").read_text())["updates"]==3
    dest = folder/"density/persistence/4.json"
    saved = dest.read_bytes()
    dest.unlink()
    run.run(args,tmp_path,root)
    assert dest.read_bytes()==saved
    args.step = 10
    with pytest.raises(ValueError,match="changed"):
        run.run(args,tmp_path,root)

def test_drag_scale_ambiguity():
    # With SRP off, doubling A/m and halving density must leave motion unchanged.
    env = environment(WEATHER,T,60,1.7,"persistence")
    baseline = Hybrid("fixed",{"drag"})
    learned = Hybrid("density",{"drag"})
    with torch.no_grad():
        learned.density[-1].bias.fill_(np.arctanh(np.log(.5)/2))
        y = elements(X)
        a = baseline.rhs(0,y,env,.02)
        b = learned.rhs(0,y,env,.04)
        torch.testing.assert_close(a,b,rtol=1e-12,atol=1e-20)


def test_aggregate(tmp_path):
    from debris.aggregate import aggregate
    fold = tmp_path/"cosmos1408"
    for seed in range(5):
        path = fold/f"seed{seed}"/"fixed"
        (path/"persistence").mkdir(parents=True)
        prepare.atomic(path/"manifest.json",dict(model="fixed",fold=fold.name,seed=seed,
                       weather=["persistence"],test=["1"]))
        prepare.atomic(path/"complete.json",{})
        prepare.atomic(path/"persistence/1.json",{str(h):dict(status="ok",km=seed)
                                                for h in run.HORIZONS})
    values = aggregate(fold)["metrics"]["30"]["fixed"]["median_km"]
    assert values["mean"]==2 and values["sample_sd"]==pytest.approx(np.sqrt(2.5))

def test_annual_tle_import_row(tmp_path):
    from collections import Counter
    from debris.import_spacetrack import catalog, select

    path = tmp_path/"satcat.csv"
    path.write_text("NORAD_CAT_ID,INTLDES,SATNAME,OBJECT_TYPE,DECAY\n"
                    "5,82092B,COSMOS 1408 DEB,DEBRIS,2022-03-17\n"
                    "7,82092C,UNKNOWN DEB,DEBRIS,\n")
    members, review = catalog(path)
    assert members == {"5": ("cosmos1408","2022-03-17")}
    assert review[0]["id"] == "7"
    first = b"1 00005U 58002B   21335.78495062  .00000023  00000-0  28098-4 0  4753"
    second = b"2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.82419157413667"
    result = list(select([first,second],members,Counter()))
    assert len(result) == 1 and result[0][2].startswith("2021-12-01T")
    from debris.import_spacetrack import FIELDS
    converted = prepare.state(dict(zip(FIELDS,result[0])))
    assert converted is not None and np.isfinite(converted).all()


def test_batched_track_conversion_preserves_labels(tmp_path):
    import sqlite3
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE gp (id,t,r,s,z,u,v,w,b,PRIMARY KEY(id,t))")
    sample = (6800.,0.,0.,0.,7.6,0.,.0001)
    rows = [("20",T,*sample),("9",T+60,*sample),("20",T+120,*sample)]
    db.executemany("INSERT INTO gp VALUES (?,?,?,?,?,?,?,?,?)",rows)
    index = prepare.write_tracks(db,{"9":"fengyun","20":"iridium"},tmp_path,max_rows=2)
    assert index == {"9":"fengyun","20":"iridium"}
    for key in index:
        expected = prepare.transform([row[1:] for row in rows if row[0]==key])
        np.testing.assert_allclose(np.load(tmp_path/f"{key}.npy"),expected,atol=1e-8)


def test_frame_grid_matches_direct_astropy_between_knots():
    from debris.frame_grid import FrameGrid
    rows = [(T+dt,6800.,0.,0.,0.,7.6,0.,.0001) for dt in (0.,453.,897.,1800.)]
    direct = prepare.transform(rows)
    gridded = FrameGrid()(rows)
    np.testing.assert_array_equal(gridded[:,[0,7]],direct[:,[0,7]])
    np.testing.assert_allclose(gridded[:,1:4],direct[:,1:4],rtol=0,atol=.002)
    np.testing.assert_allclose(gridded[:,4:7],direct[:,4:7],rtol=0,atol=5e-6)


def test_compiled_forecast_matches_reference_with_nonzero_density():
    pytest.importorskip("numba")
    from debris.fast_forecast import propagate
    env = environment(WEATHER,T,3600,1.7,"persistence")
    model = Hybrid("joint")
    with torch.no_grad():
        model.density[-1].weight.fill_(.1)
        model.density[-1].bias.fill_(.2)
        area = torch.tensor(.032,dtype=torch.float64)
        targets = [600.,1817.,3600.]
        expected = list(model.propagate(X,env,area,targets,step=30.))
        actual = list(propagate(model,X,env,area,targets,step=30.))
    torch.testing.assert_close(torch.stack(actual),torch.stack(expected),rtol=0,atol=1e-6)
