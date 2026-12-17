"""Read historical summary tables without installing any packages."""
from pathlib import Path
import csv

root = Path(__file__).resolve().parents[1] / "results"


def rows(relative_path):
    with (root / relative_path).open(encoding="utf8", newline="") as stream:
        yield from csv.DictReader(stream)


print("H25 primary comparison, all launches")
print("year  model          coverage   mean radius (km)   pinball loss")
for r in rows("h25-v1/comparison.csv"):
    if r["unit"] == "all" and r["scope"] == "primary" and r["method"] in {
        "h24", "joint", "pool_raw", "pool_budget"
    }:
        print(f"{r['year']}  {r['method']:13} {float(r['coverage']):8.2%} "
              f"{float(r['radius']):17.2f} {float(r['loss']):14.2f}")

print("\nH26 valid brackets within 48 h per side (primary 24 h analysis pending)")
for year in (2023, 2024, 2025):
    counts = rows(f"h26-v1/{year}/counts.csv")
    print(year, sum(int(r["n"]) for r in counts if r["status"] == "pair"))

