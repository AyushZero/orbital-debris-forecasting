"""Report one seed and fold. Refuse incomplete runs or mismatched cohorts."""
from collections import Counter
import json
from pathlib import Path
import sys
from statistics import mean, median
from .prepare import atomic
from .run import HORIZONS


def read(path):
    return json.loads(path.read_text())


def report(folder, mode="persistence"):
    models = [k for k in ("fixed","density","encoder","joint") if (folder/k).exists()]
    if "fixed" not in models:
        raise ValueError("fixed baseline required")
    settings = None
    result = {}
    for model in models:
        base = folder/model
        read(base/"complete.json")
        cfg = read(base/"manifest.json")
        if cfg.pop("model") != model or mode not in cfg["weather"]:
            raise ValueError("model or weather mismatch")
        if settings is not None and cfg != settings:
            raise ValueError("mismatched runs")
        settings = cfg
        result[model] = {k:read(base/mode/f"{k}.json") for k in cfg["test"]}
    summary = dict(mode=mode,gate="undecided",metrics={})
    for h in map(str,HORIZONS):
        rows = {}
        for model, predictions in result.items():
            counts = Counter(v[h]["status"] for v in predictions.values())
            pairs = [(v[h]["km"],result["fixed"][k][h]["km"]) for k,v in predictions.items()
                     if v[h]["status"] == result["fixed"][k][h]["status"] == "ok"]
            row = dict(counts=counts,pairs=len(pairs))
            if pairs:
                scores, fixed = zip(*pairs)
                row.update(mean_km=mean(scores),median_km=median(scores),paired_fixed_median_km=median(fixed),
                           median_delta_km=median(a-b for a,b in pairs))
                if (h=="30" and model=="density" and mode=="persistence" and
                        settings["fold"]=="cosmos1408" and not settings["disable"] and
                        not counts["integration_failed"] and not rows["fixed"]["counts"]["integration_failed"]
                        and len(pairs)==counts["ok"]==rows["fixed"]["counts"]["ok"]):
                    summary["gate"] = "pilot_pass" if median(scores)<median(fixed) else "pilot_fail"
            rows[model] = row
        summary["metrics"][h] = rows
    atomic(folder/f"summary-{mode}.json",summary)
    return summary


if __name__ == "__main__":
    print(json.dumps(report(Path(sys.argv[1]), *sys.argv[2:]),indent=2))
