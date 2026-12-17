"""Retain raw benchmark scores, adding a symmetric altitude-domain sensitivity table."""
import csv
from collections import Counter
import numpy as np
from debris.model import R
from debris.prepare import CLEAN, DATES, atomic
from research.catalogue_reference import OUT, TOLERANCE, save_csv


def classify(reference_km, prediction_km):
    if not np.isfinite([reference_km,prediction_km]).all():
        return "nonfinite"
    if not 120 < reference_km-R/1000 <= 2100:
        return "reference_outside"
    if not 120 < prediction_km-R/1000 <= 2100:
        return "prediction_outside"
    return "inside"


def main():
    all_rows = {}
    by_id = {}
    for h in TOLERANCE:
        with (OUT/f"events-{h}d.csv").open() as f:
            records = list(csv.DictReader(f))
        all_rows[h] = records
        for row in records:
            if row["status"]=="ok":
                by_id.setdefault(row["id"],[]).append(row)
    flagged = []
    for key,group in by_id.items():
        track = np.load(CLEAN/f"{key}.npy")
        for row in group:
            t = float(row["epoch"])
            j = np.searchsorted(track[:,0],t)
            if track[j,0]!=t:
                raise ValueError("Label alignment changed")
            ref = np.linalg.norm(track[j,1:4])/1000
            pred = ref+float(row["radius_delta_km"])
            row.update(reference_radius_km=ref,predicted_radius_km=pred,domain=classify(ref,pred))
            if row["domain"]!="inside":
                flagged.append(row)
    summary = []
    for cloud in (*DATES,"all"):
        for h,rows in all_rows.items():
            selected = [r for r in rows if cloud=="all" or r["cloud"]==cloud]
            counts = Counter(r.get("domain",r["status"]) for r in selected)
            values = [float(r["error_km"]) for r in selected if r.get("domain")=="inside"]
            summary.append(dict(cloud=cloud,horizon=h,tracks=len(selected),in_domain=len(values),
                                reference_outside=counts["reference_outside"],
                                prediction_outside=counts["prediction_outside"],
                                nonfinite=counts["nonfinite"],
                                sgp4_failures=sum(n for s,n in counts.items() if s.startswith("sgp4_")),
                                mean_km=float(np.mean(values)),median_km=float(np.median(values))))
    save_csv(OUT/"domain-sensitivity.csv",summary)
    atomic(OUT/"outside-domain.json",flagged)
    print([r for r in summary if r["cloud"]=="all"])


if __name__=="__main__":
    main()
