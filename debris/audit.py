"""Count usable arcs and horizons before spending compute. No fitting."""
from collections import Counter
import json
import numpy as np
from .prepare import CLEAN, DATES, DAY, atomic
from .run import prefix, arcs, matches


def audit(clean=CLEAN):
    index = json.loads((clean/"index.json").read_text())
    weather = {int(d) for d in json.loads((clean/"weather.json").read_text())}
    counts = {c:Counter() for c in DATES}
    for key,cloud in index.items():
        row = counts[cloud]
        track = np.load(clean/f"{key}.npy")
        if not np.isfinite(track).all() or (np.diff(track[:,0])<=0).any():
            raise ValueError(f"invalid time series {key}")
        row["tracks"] += 1
        info = prefix(track)
        if info is None:
            row["short_prefix"] += 1
            continue
        i,_ = info
        row["prefix_ok"] += 1
        for hours in (12,24):
            row[f"tracks_with_arcs_{hours}h"] += int(any(True for _ in arcs(track,i,hours)))
        for h,_ in matches(track,i):
            row[f"labels_{h}d"] += 1
        first = int(track[i,0]//DAY)-81
        last = int(track[-1,0]//DAY)
        row["weather_gaps_in_track"] += int(any(d not in weather for d in range(first,last+1)))
    atomic(clean/"audit.json",counts)
    return counts


if __name__ == "__main__":
    print(json.dumps(audit(),indent=2))
