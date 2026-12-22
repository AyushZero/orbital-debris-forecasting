"""Post-hoc support and coverage diagnostics. No changes to forecast weights."""
import csv
import numpy as np
from research.cloud_alt_profile import OUT
from research.cloud_panel import save_csv


def main():
    with (OUT/"detail.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    table = []
    for panel in ("original","sync"):
        for h in ("30","90","180"):
            group = [r for r in rows if r["panel"]==panel and r["h"]==h]
            def values(k):
                return np.array([float(r[k]) for r in group])
            hp = values("perigee")
            category = np.where(hp<values("lower"),"below",np.where(hp>values("upper"),"above","between"))
            parent = np.array([r["cloud"] for r in group])
            for cloud in ("all",*sorted(set(parent))):
                for band in ("all","above","below","between"):
                    keep = np.ones(len(group),bool)
                    if cloud!="all":
                        keep &= parent==cloud
                    if band!="all":
                        keep &= category==band
                    if not keep.any():
                        continue
                    y = values("profile")[keep]
                    z = values("calibrated")[keep]
                    rad = values("transfer_km")[keep]
                    table.append(dict(panel=panel,h=h,cloud=cloud,band=band,n=len(y),
                        profile=np.median(y),scalar=np.median(z),sgp4=np.median(values("sgp4")[keep]),
                        paired_median_change=np.median(y-z),win_rate=np.mean(y<z),
                        radius80_km=np.median(rad),profile_coverage=np.mean((y<=rad)&(y<20000)),
                        scalar_coverage=np.mean((z<=rad)&(z<20000))))
    save_csv(OUT/"support.csv",table)


if __name__=="__main__":
    main()
