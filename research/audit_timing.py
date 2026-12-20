"""Metadata feasibility only. Never extract state vectors or score a forecast."""
import csv
from pathlib import Path
from zipfile import ZipFile


def main():
    root = Path("data/raw/space-track")
    with (root / "satcat.csv").open() as f:
        epochs = {r["NORAD_CAT_ID"].encode(): set() for r in csv.DictReader(f)
                  if r["INTLDES"].startswith("2006-026") and r["SATNAME"] == "COSMOS 2421 DEB"}
    with ZipFile(root / "tle2008.txt.zip") as z, z.open("tle2008.txt") as stream:
        for line in stream:
            if line.startswith(b"1 ") and line[2:7] in epochs and line[18:20] == b"08":
                epochs[line[2:7]].add(float(line[20:32]))
    origins = []
    for days in epochs.values():
        if days:
            prefix = sorted(t for t in days if t <= min(days) + 14)
            if len(prefix) >= 3 and prefix[-1] - prefix[0] >= 7:
                origins.append((days, prefix[-1]))
    print("members, observed, timed prefixes", len(epochs), sum(map(bool, epochs.values())), len(origins))
    for horizon, tolerance in [(7, .5), (30, 1)]:
        print(horizon, sum(any(abs(t - origin - horizon) <= tolerance for t in days)
                           for days, origin in origins))


if __name__ == "__main__":
    main()
