"""Check the complete catalogue, trained event pilots and supplementary comparisons."""
import csv
from pathlib import Path
from collections import Counter

import numpy as np
from debris.prepare import CLEAN, atomic
from debris.report import read
from debris.run import FOLDS
from research.extension import select
from research.catalogue_reference import OUT, TOLERANCE


def records(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def check():
    index = read(CLEAN/"index.json")
    assert len(index)==sum(r["tracks"] for r in read(CLEAN/"audit.json").values())
    check = read(OUT/"complete.json")
    assert check["rows"]==len(index)*len(TOLERANCE)
    all_cases = {}
    for h in TOLERANCE:
        cases = records(OUT/f"events-{h}d.csv")
        assert len(cases)==len(index) and {r["id"] for r in cases}==set(index)
        for r in cases:
            assert r["cloud"]==index[r["id"]]
            if r["status"]=="ok":
                assert np.isfinite(float(r["error_km"]))
                assert abs(float(r["actual_days"])-h)<=TOLERANCE[h]
        if h==30:
            all_cases = {r["id"]:r for r in cases}
    result = {}
    for fold in ("fengyun","both2009","cosmos1408"):
        root = Path("results/pilot")/fold/"seed0"
        pilot = read(root/"density/manifest.json")
        assert all(index[k] not in FOLDS[fold] for k in pilot["train"])
        assert all(index[k] in FOLDS[fold] for k in pilot["test"])
        updates = read(root/"density/complete.json")["updates"]
        training = [read(p) for p in (root/"density").glob("train-*.json")]
        assert len(training)==pilot["epochs"]*len(pilot["train"])
        assert sum(len(r["loss"]) for r in training)==updates
        assert {r["key"] for r in training}==set(pilot["train"])
        for model in ("density","fixed"):
            for mode in ("persistence","observed"):
                for obj in pilot["test"]:
                    forecast = read(root/model/mode/f"{obj}.json")
                    assert set(forecast)=={"30","90","180"}
        folder = Path("results/extension")/fold/"n64"
        manifest = read(folder/"manifest.json")
        expected = [k for c in FOLDS[fold] for k in
                    select(index,c,set(pilot["test"]),64//len(FOLDS[fold]))]
        assert manifest["ids"]==expected
        assert not set(expected)&set(pilot["test"]+pilot["train"])
        outcomes = records(folder/"scores.csv")
        assert [r["id"] for r in outcomes]==expected
        counts = Counter(r["status"] for r in outcomes)
        assert counts==read(folder/"summary.json")["counts"]
        paired = records(folder/"three-way.csv")
        assert len(paired)==len({r["id"] for r in paired})
        source = {r["id"]:r for r in outcomes}
        assert {r["id"] for r in paired}=={r["id"] for r in outcomes if r["status"]=="paired"
                                           and all_cases[r["id"]]["status"]=="ok"}
        for row in paired:
            ref=all_cases[row["id"]]
            assert all(row[k]==v for k,v in source[row["id"]].items())
            assert row["epoch"]==ref["epoch"]
            assert row["sgp4_km"]==ref["error_km"]
        summary = read(folder/"three-way.json")
        for field,key in (("fixed_error_km","wins"),("sgp4_km","density_beats_sgp4")):
            assert summary[key]==sum(float(r["density_error_km"])<float(r[field]) for r in paired)
        for model,field in (("fixed","fixed_error_km"),("density","density_error_km"),("sgp4","sgp4_km")):
            assert np.isclose(summary[f"{model}_median_km"],np.median([float(r[field]) for r in paired]))
        result[fold]=dict(updates=updates,training_failures=sum(r["failed"] for r in training),
                          tested=len(expected),matched=len(paired),outcomes=counts)
    return result


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    evidence = check()
    atomic(Path("results/extension/verified.json"),evidence)
    print(evidence)
