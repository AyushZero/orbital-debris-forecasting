"""Reproduce matched validation scores from seven-field Cartesian histories."""
import csv
from research.arc_forecast import forecast
from research.arc_fit import np,read,OUT,CLEAN,interval


def check(aligned=False):
    path = OUT/"aligned.csv" if aligned else OUT/"robust"/"validation.csv"
    with path.open() as f:
        scores = {(r["id"],int(r["h"])):float(r["km" if aligned else "rolling"]) for r in csv.DictReader(f)}
    val = read(OUT/"val.json")
    assert len(scores)==len(val)==569
    for k in ["29728","30240","31492"]:
        rows = [r for r in val if r["id"]==k]
        assert rows
        x = np.load(CLEAN/(k+".npy"))[:len(rows[0]["t"]),:7]
        pred = forecast(x,[r["days"] for r in rows],"aligned" if aligned else "rolling")
        for r,y in zip(rows,pred["forecasts"]):
            err = np.linalg.norm(np.array(y["km"])-r["truth"])
            assert abs(scores[k,r["h"]]-err)<1.e-4
        print("reproduced",k,pred["used"])
    with (OUT/"robust"/"validation.csv").open() as f:
        baseline = {(r["id"],int(r["h"])):float(r["sgp4"]) for r in csv.DictReader(f)}
    for h in (7,30):
        rows = [r for r in val if r["h"]==h]
        a,b = [np.array([d[r["id"],h] for r in rows]) for d in (scores,baseline)]
        print(h,sum(a<b),interval(a,b,rows))
        for c in ("fengyun","cosmos2251","iridium"):
            mask = [r["cloud"]==c for r in rows]
            print(c,np.median(a[mask]),np.median(b[mask]))


if __name__=="__main__":
    check()
    check(True)
