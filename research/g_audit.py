"""Check propagation scores and sensitivity to delaying the sphere calibration."""
import numpy as np
from research.g_grid import ROOT, data, FACTORS, load, read, seal, save_csv, digest
from research.h16 import verify


def main():
    verify(ROOT/"complete.json")
    verify(ROOT/"grid-complete.json")
    rows = load(ROOT/"choices.csv")
    clipped = 0
    for row in rows:
        k = row["id"]
        if row["split"]=="reserved":
            score = read(ROOT/"test"/(k+".json"))
            prior = read(ROOT/"features"/(k+".json"))["prior"]
            for key, area in score["areas"].items():
                assert area==np.clip(prior*float(row[key]),.002,.2)
        else:
            prior = read(data.OUT/"features"/(k+".json"))["prior"]
            clipped += int(prior*16>=.2)
    for name,expected in read(ROOT/"frozen.json")["weights"].items():
        assert digest(ROOT/"fit"/name)==expected
    folder = ROOT.parent/"g-anchor-v1"
    table = load(folder/"heldout.csv")
    assert digest(folder/"heldout.csv")==read(folder/"complete.json")["table"]
    lagged = []
    for previous,row in zip(table,table[1:]):
        assert int(previous["interval"])+1==int(row["interval"])
        adjusted = float(previous["factor"])*float(row["expected_m"])
        lagged.append(dict(interval=row["interval"],original=float(row["original_abs_m"]),
                           lagged=abs(adjusted-float(row["observed_m"]))))
    save_csv(folder/"lagged.csv",lagged)
    result = dict(saturated=clipped,original=np.median([r["original"] for r in lagged]),
                  lagged=np.median([r["lagged"] for r in lagged]),
                  wins=sum(r["lagged"]<r["original"] for r in lagged))
    seal(ROOT/"audit.json",result)
    print(result)


if __name__=="__main__":
    main()
