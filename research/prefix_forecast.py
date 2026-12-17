"""Evaluate the prefix least-squares A/m comparator on the existing pilot cohort."""
import json
from pathlib import Path

import numpy as np
import torch

from debris.model import Hybrid
from debris.prepare import CLEAN, atomic
from debris.run import HORIZONS, forecast


@torch.no_grad()
def main():
    results = Path("results")
    pilot = results/"pilot/cosmos1408/seed0"
    fixed = pilot/"fixed"
    cfg = json.loads((fixed/"manifest.json").read_text())
    fit = json.loads((results/"pilot-prefix-least-squares.json").read_text())
    weather = {int(k):v for k,v in json.loads((CLEAN/"weather.json").read_text()).items()}
    report = {}
    out = pilot/"prefix-least-squares"
    for mode in cfg["weather"]:
        folder = out/mode
        folder.mkdir(parents=True,exist_ok=True)
        report[mode] = {}
        for key in cfg["test"]:
            path = folder/f"{key}.json"
            if "area" not in fit[key]:
                report[mode][key] = dict(status=fit[key]["status"])
                continue
            model = Hybrid("fixed",reference=fit[key]["area"])
            track = np.load(CLEAN/f"{key}.npy")
            forecast(model,track,weather,mode,cfg["step"],path,fast=cfg["fast"])
            predicted = json.loads(path.read_text())
            baseline = json.loads((fixed/mode/f"{key}.json").read_text())
            row = {}
            for h in map(str,HORIZONS):
                a,b = predicted[h],baseline[h]
                row[h] = dict(prefix_status=a["status"],fixed_status=b["status"])
                if a["status"] == b["status"] == "ok":
                    row[h].update(prefix_error_km=a["km"],fixed_error_km=b["km"],
                                  delta_km=a["km"]-b["km"])
            report[mode][key] = row
    atomic(out/"summary.json",report)
    print(json.dumps(report))


if __name__ == "__main__":
    main()
