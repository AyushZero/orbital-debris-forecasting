"""Frozen H14 radius and feedback plus the H15 severity-based comparison."""
from pathlib import Path
from unittest.mock import patch
import numpy as np
from threadpoolctl import threadpool_limits

from research import h14_geometry as model
from research.h14_followup import feedback, pooled
from research.h15 import ROOT, digest, log, read, seal, verify


def observations(group, year):
    with patch.object(model, "ROOT", ROOT):
        return model.observations(group, year)


def original_radius(past, query):
    previous = model.radii(past)["bstar_ml"]
    ratios = model.col(past, "sgp4") / previous
    factors = model.multipliers(model.coords(past), ratios, model.coords(query))
    return model.radii(query)["bstar_ml"] * factors


def severity_feedback(rows, base, anchor):
    day_values = model.col(rows, "day")
    origins = model.col(rows, "origin")
    epochs = model.col(rows, "epoch")
    errors = model.col(rows, "sgp4")
    out = base.copy()
    previous = []
    for day in np.unique(day_values):
        current = day_values == day
        cutoff = min(origins[current]) - 5 * 86400
        completed = [idx for idx in previous if max(epochs[idx]) <= cutoff][-2:]
        factor = anchor
        if completed:
            eligible = np.logical_or.reduce(completed)
            if eligible.sum() >= 20:
                ratio = model.threshold(errors[eligible] / base[eligible])
                factor = np.sqrt(anchor * np.clip(ratio, 1, 1.5))
        out[current] *= factor
        previous.append(current)
    return out


def training():
    with patch.object(model, "ROOT", ROOT):
        return model.fit()[1]


def freeze():
    verify(ROOT / "protocol.json")
    selected = ROOT / "selected.json"
    assert read(selected)["inventory"] == digest(ROOT / "inventory.csv")
    assert read(selected)["groups"]
    paths = [selected, ROOT / "protocol.json", ROOT / "members.csv"]
    params = {}
    for group in read(selected)["groups"]:
        past = observations(group, 2024)
        params[group] = pooled(past)
        paths.extend(ROOT / "2024" / f"{group}{suffix}" for suffix in
                     (".csv", "-scores.json", "-calibration.json"))
    seal(ROOT / "freeze.json", dict(training=training(), anchors=params,
         inputs={p.as_posix(): digest(p) for p in paths}))
    log("H15d Anchors and training sealed before 2025 scoring.")


def verify_freeze():
    manifest = read(ROOT / "freeze.json")
    for path, expected in manifest["inputs"].items():
        assert digest(Path(path)) == expected
    assert manifest["training"] == training()
    return manifest


def predict(group, past, test, manifest):
    start = min(model.col(test, "origin"))
    assert manifest["training"]["latest"] <= start - 5 * 86400
    params = model.calibration(past, start)
    base = original_radius(past, test)
    return dict(group=model.col(test, "sgp4_frozen") * params["factor"],
                bstar_ml=base, feedback=feedback(test, base),
                severity=severity_feedback(test, base, manifest["anchors"][group]))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        freeze()
