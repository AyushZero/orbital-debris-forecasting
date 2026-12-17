import numpy as np
from research.h16_model import factors
from research.h12 import utc


def test_shared_correction_excludes_immature_labels_and_unfinished_days():
    day = 100
    cutoff = int(utc(2025)/86400) + day
    weather = {str(t): [150.] for t in range(cutoff-31,cutoff-3)}
    last = (cutoff-8)*86400
    history = [dict(day=20,last=last,rates=[.8,.8,.8]),
               dict(day=60,last=last+1,rates=[.1,.1,.1])]
    info = factors(day,history,weather)
    assert info["prior_day"] == 20
    assert np.isclose(info["joint"],np.exp(.1))
    history[0]["rates"].pop()
    assert factors(day,history,weather)["joint"] == 1.
    for t in range(cutoff-10,cutoff-3):
        weather[str(t)] = [50.]
    assert factors(day,history,weather)["solar"] == 1.15
