"""Alternative scalar selected by the training mean of cloud medians."""
from concurrent.futures import ProcessPoolExecutor
from unittest.mock import patch
import numpy as np
from research.g_grid import ROOT, FACTORS, load, read, rollout, save_csv, log, data
from research.h16 import verify
from research.area2_fit import FAIL_KM


def one(job):
    row,area = job
    with patch.object(rollout,"OUT",ROOT):
        return rollout.score_one(("sensitivity",row,{"alternative":area}))


def main():
    verify(ROOT/"complete.json")
    (ROOT/"sensitivity").mkdir(exist_ok=True)
    fit = [r for r in load(ROOT/"grid.csv") if r["split"]=="fit"]
    means = [np.mean([np.median([float(r[str(i)] or FAIL_KM) for r in fit if r["cloud"]==g])
                      for g in data.EARLY]) for i in range(len(FACTORS))]
    factor = FACTORS[np.argmin(means)]
    reserved = [r for r in load(ROOT/"selection.csv") if r["split"]=="reserved"]
    jobs = [(r,float(np.clip(factor*read(ROOT/"features"/(r["id"]+".json"))["prior"],.002,.2)))
            for r in reserved]
    with ProcessPoolExecutor(max_workers=4) as pool:
        scores = list(pool.map(one,jobs))
    rows = []
    for score in scores:
        error = score["errors"]["alternative"]
        full = read(ROOT/"test"/(score["id"]+".json"))["errors"]["full"]
        km = error if error is not None else FAIL_KM
        rows.append(dict(id=score["id"],cloud=score["cloud"],factor=factor,km=km,
                         failed=int(error is None),change=(full if full is not None else FAIL_KM)-km))
    save_csv(ROOT/"sensitivity"/"scores.csv",rows)
    medians = [float(np.median([r["km"] for r in rows if r["cloud"]==g])) for g in data.EARLY]
    result = dict(training=means, factor=float(factor), medians=medians,mean=float(np.mean(medians)),
                  failed=sum(r["failed"] for r in rows))
    data.atomic(ROOT/"sensitivity"/"complete.json",result)
    log(f"G02 alternative scalar {factor}x mean of medians {result['mean']:.3f} km.")


if __name__=="__main__":
    main()
