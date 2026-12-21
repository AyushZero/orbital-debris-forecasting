import numpy as np
import pytest
from research.leo_forecast import check_orbit,MU,R,predict,read
from research.aligned_data import DEST,OUT,CLEAN
import csv


def test_apogee():
    rp=R+700000
    for ra in (rp,R+30000000):
        v=np.sqrt(MU*(2/rp-2/(rp+ra)))
        x=[[0,rp,0.,0.,0.,v,0.]]
        if ra==rp:
            check_orbit(x)
        else:
            with pytest.raises(ValueError,match="apogee"):
                check_orbit(x)


@pytest.mark.skipif(not (DEST/"validation.csv").exists(),reason="local study artifacts required")
def test_replay():
    rows=[r for r in read(OUT/"val.json") if r["id"]=="29728"]
    assert len(rows)==2
    x=np.load(CLEAN/"29728.npy")[:len(rows[0]["t"]),:7]
    outputs=predict(x,[r["days"] for r in rows])
    with (DEST/"validation.csv").open() as f:
        expected={int(r["h"]):float(r["tail"]) for r in csv.DictReader(f) if r["id"]=="29728"}
    for r,out in zip(rows,outputs):
        assert np.linalg.norm(np.array(out["tail"])-r["truth"])==pytest.approx(expected[r["h"]],abs=1.e-4)
