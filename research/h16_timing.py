"""Post hoc timing sensitivity. Shifted factors may use future information."""
import numpy as np
from research.h16 import ROOT, read, load, save_csv, digest
from research.rolling_eval import col
from research.rolling_audit import measure


def main():
    tables = read(ROOT/"complete.json")["tables"]
    for name, expected in tables.items():
        assert digest(ROOT/name) == expected
    factors = load(ROOT/"adjustments.csv")
    dates = col(factors,"day")
    scales = col(factors,"joint")
    variants = {f"shift_{shift}":np.roll(scales,shift) for shift in range(len(scales))}
    variants["constant"] = np.full_like(scales,np.exp(np.log(scales).mean()))
    results = []
    for group in read(ROOT/"selected.json")["groups"]:
        rows = load(ROOT/f"{group}-predictions.csv")
        indices = np.searchsorted(dates,col(rows,"day"))
        for name, sequence in variants.items():
            x = col(rows,"feedback") * sequence[indices]
            if name == "shift_0":
                np.testing.assert_allclose(x,col(rows,"joint"))
            stats = measure(col(rows,"error"),x)
            results.append(dict(group=group,method=name,gap=abs(stats["coverage"]-.9),**stats))
    save_csv(ROOT/"sensitivity.csv", [dict(method=name,**{
        k:np.mean([row[k] for row in results if row["method"]==name])
        for k in ("coverage","gap","loss","median_km")}) for name in variants])


if __name__=="__main__":
    main()
