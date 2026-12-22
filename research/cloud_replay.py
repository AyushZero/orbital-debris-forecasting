"""Recompute the original E09C fixed comparator on its exact matched cohort."""
import csv
from unittest.mock import patch
import numpy as np
import torch
from debris.model import Hybrid
from research import extension
from research.compiled_orbit import propagate
from research.cloud_panel import CLEAN,OUT,save_csv,json


def replay():
    torch.set_num_threads(1)
    weather = {int(k):v for k,v in json.loads((CLEAN/"weather.json").read_text()).items()}
    net = Hybrid("fixed").eval()
    rows = []
    with open("results/pilot-compiled-v1/supplement/matched.csv") as f:
        with patch.object(extension,"propagate",propagate):
            for r in csv.DictReader(f):
                x = np.load(CLEAN/(r["id"]+".npy"))
                result = extension.score(x,weather,{"fixed":net})
                assert result["status"]=="paired" and float(r["epoch"])==result["epoch"]
                rows.append(dict(id=r["id"],fold=r["fold"],epoch=r["epoch"],
                                 saved=r["fixed"],fixed=result["fixed_error_km"]))
    save_csv(OUT/"fixed.csv",rows)
    print(len(rows),max(abs(float(r["saved"])-r["fixed"]) for r in rows))


if __name__=="__main__":
    replay()
