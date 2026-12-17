"""Save and print the raw-to-clean Space-Track audit after preparation."""
import csv
import json
from collections import Counter
from pathlib import Path
from datetime import datetime, timezone

import numpy as np

from .import_spacetrack import catalog
from .prepare import RAW, CLEAN, DATES, atomic


def main():
    audit = json.loads((CLEAN/"audit.json").read_text())
    counts = json.loads((CLEAN/"counts.json").read_text())
    index = json.loads((CLEAN/"index.json").read_text())
    members, review = catalog(RAW/"space-track/satcat.csv")
    rows = {cloud:Counter(audit[cloud]) for cloud in DATES}
    windows = {}
    for cloud in rows:
        rows[cloud]["catalog_members"] = sum(c==cloud for c,_ in members.values())
        rows[cloud]["catalog_decayed"] = sum(c==cloud and bool(d) for c,d in members.values())
        rows[cloud]["no_clean_track"] = rows[cloud]["catalog_members"]-rows[cloud]["tracks"]
    def iso(epoch):
        return datetime.fromtimestamp(epoch, timezone.utc).isoformat()
    for key, cloud in index.items():
        track = np.load(CLEAN/f"{key}.npy",mmap_mode="r")
        rows[cloud]["clean_states"] += len(track)
        first, last = track[0,0], track[-1,0]
        lo,hi = windows.get(cloud,(first,last))
        windows[cloud] = min(lo,first), max(hi,last)
    for cloud,(lo,hi) in windows.items():
        rows[cloud]["first_epoch_utc"] = iso(lo)
        rows[cloud]["last_epoch_utc"] = iso(hi)
    if sum(row["clean_states"] for row in rows.values()) != counts["kept"]:
        raise ValueError("Raw-to-clean row counts disagree")
    years = {}
    for receipt in sorted(RAW.glob("annual-*.json")):
        years[receipt.stem.split("-")[-1]] = json.loads(receipt.read_text())["counts"]
    raw_count = sum(row["written"] for row in years.values())
    if raw_count != sum(v for k,v in counts.items() if k != "empty_tracks"):
        raise ValueError("Annual receipts and preparation row counts disagree")
    evidence = dict(annual=years,raw_selected_rows=raw_count,preparation=counts,
                    exclusions_review=review,clouds=rows)
    path = Path("results")
    atomic(path/"space-track-flow.json", evidence)
    fields = list(dict.fromkeys(key for row in rows.values() for key in row))
    staged=path/"space-track-flow.csv.part"
    with staged.open("w", newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=["cloud",*fields])
        writer.writeheader()
        writer.writerows(dict(cloud=cloud,**row) for cloud,row in rows.items())
    staged.replace(path/"space-track-flow.csv")
    print(json.dumps(evidence,indent=2))


if __name__ == "__main__":
    main()
