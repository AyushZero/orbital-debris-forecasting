"""Count available catalogue epochs in three previously screened cohorts."""
from collections import Counter
import csv
from datetime import date, datetime, timedelta, timezone
from research.h16_diagnose import ROOT, read, digest, save_csv


def main():
    rows = []
    for cohort in ("h13-v2", "h14-v1", "h15-v1"):
        folder = ROOT.parent / cohort / "2025"
        path = folder / "elements.csv"
        assert digest(path) == read(folder / "extract.json")["table"]
        with path.open() as stream:
            counts = Counter(datetime.fromtimestamp(float(row["epoch"]), timezone.utc).date()
                             for row in csv.DictReader(stream))
        for offset in range(9):
            day = date(2025,4,26) + timedelta(days=offset)
            rows.append(dict(cohort=cohort, date=day.isoformat(), epochs=counts[day]))
    save_csv(ROOT / "archive_counts.csv", rows)


if __name__ == "__main__":
    main()
