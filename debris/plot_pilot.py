"""Save a fixed-drag pilot plot and status table after a completed run."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .prepare import CLEAN
from .run import HORIZONS, prefix, matches


def main(fold, mode):
    source = fold/"fixed"
    if not (source/"complete.json").is_file():
        raise ValueError(f"Run is incomplete: {source}")
    manifest = json.loads((source/"manifest.json").read_text())
    if mode not in manifest["weather"]:
        raise ValueError(f"Weather scenario absent: {mode}")
    fig, (errors, orbits) = plt.subplots(1, 2, figsize=(11,4.6),layout="constrained")
    rows = []
    for key in manifest["test"]:
        track = np.load(CLEAN/f"{key}.npy")
        result = json.loads((source/mode/f"{key}.json").read_text())
        info = prefix(track)
        labels = {} if info is None else dict(matches(track,info[0]))
        scored = sum(result[str(h)]["status"]=="ok" for h in HORIZONS)
        if scored:
            plotted = [result[str(h)] for h in HORIZONS if result[str(h)]["status"]=="ok"]
            line, = errors.plot([r["days"] for r in plotted],[r["km"] for r in plotted],
                                marker="o",label=key)
        for h in HORIZONS:
            prediction = result[str(h)]
            rows.append(dict(id=key,horizon_days=h,status=prediction["status"],
                             actual_days=prediction.get("days"),error_km=prediction.get("km")))
            if prediction["status"] != "ok":
                continue
            label = track[labels[h],1:4]/1000
            predicted = np.array(prediction["position_m"])/1000
            orbits.plot([label[0],predicted[0]],[label[1],predicted[1]],
                        color=line.get_color(),alpha=.45)
            orbits.scatter(*label[:2],marker="o",facecolors="none",edgecolors=line.get_color())
            orbits.scatter(*predicted[:2],marker="x",color=line.get_color())
    errors.set(xlabel="Elapsed days",ylabel="3D position error (km)",title="Error at available epochs")
    errors.set_xticks(HORIZONS)
    errors.grid(alpha=.2)
    if errors.lines:
        errors.legend(title="Catalogue ID")
    else:
        errors.text(.5,.5,"No scored forecasts",ha="center",transform=errors.transAxes)
    orbits.set(xlabel="GCRS x (km)",ylabel="GCRS y (km)",
               title="Observed ○ and predicted × (XY projection)")
    orbits.set_aspect("equal",adjustable="datalim")
    orbits.grid(alpha=.2)
    fig.suptitle(f"Fixed-drag pilot · {manifest['fold']} · {mode}")
    fig.savefig(source/f"pilot-{mode}.png",dpi=170)
    plt.close(fig)
    with (source/f"pilot-{mode}.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["id","horizon_days","status","actual_days","error_km"])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed_folder",type=Path)
    parser.add_argument("--weather",default="persistence")
    args = parser.parse_args()
    main(args.seed_folder,args.weather)
