"""Report raw losses, observation strata and matched 30-day model comparisons."""
import csv
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from debris.prepare import CLEAN, atomic, DAY
from debris.model import R
from research.catalogue_reference import OUT, save_csv
from research.extension import paired_summary


def load_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def summarize(fold, reference, weather):
    folder = Path("results/extension")/fold/"n64"
    config = json.loads((folder/"manifest.json").read_text())
    rows = json.loads((folder/"summary.json").read_text())
    cases = []
    for key in config["ids"]:
        score = json.loads((folder/f"{key}.json").read_text())
        ref = reference[key]
        expected = score["cloud"] if fold=="both2009" else fold
        if ref["cloud"]!=expected or score["id"]!=key:
            raise ValueError("Object membership differs")
        if score["status"]!="paired" or ref["status"]!="ok":
            continue
        if score["epoch"]!=float(ref["epoch"]):
            raise ValueError("Baseline label epoch differs")
        track = np.load(CLEAN/f"{key}.npy")
        i = np.searchsorted(track[:,0],float(ref["origin"]))
        if track[i,0]!=float(ref["origin"]):
            raise ValueError("Forecast origin absent")
        previous_day = int(track[i,0]//DAY)-1
        flux,ap,*kp = weather[previous_day]
        cases.append(dict(**score,sgp4_km=float(ref["error_km"]),
            previous_flux=flux,previous_ap=ap,previous_max_kp=max(kp),
            initial_altitude_km=(np.linalg.norm(track[i,1:4])-R)/1000))
    if not cases:
        raise ValueError("No common cases")
    summary = paired_summary(cases)
    summary["all_statuses"] = rows["counts"]
    summary["sgp4_median_km"] = float(np.median([r["sgp4_km"] for r in cases]))
    summary["density_beats_sgp4"] = sum(r["density_error_km"]<r["sgp4_km"] for r in cases)
    for field in ("initial_altitude_km","previous_ap","previous_flux"):
        summary[field+"_quartiles"] = np.quantile([r[field] for r in cases],[.25,.5,.75]).tolist()
    save_csv(folder/"three-way.csv",cases)
    atomic(folder/"three-way.json",summary)
    return cases,summary


def main():
    base = Path("results/extension")
    ref = {r["id"]:r for r in load_csv(OUT/"events-30d.csv")}
    weather = {int(d):row for d,row in json.loads((CLEAN/"weather.json").read_text()).items()}
    fig,axes = plt.subplots(1,3,figsize=(15.4,5.6))
    fig.subplots_adjust(top=.78,bottom=.20,left=.08,right=.97,wspace=.33)
    for axis,fold,name in zip(axes,("fengyun","both2009","cosmos1408"),("Fengyun-1C","2009 collision","Cosmos-1408")):
        cases,result = summarize(fold,ref,weather)
        print(fold,result)
        a = np.array([r["fixed_error_km"] for r in cases])
        b = np.array([r["density_error_km"] for r in cases])
        low = .8*min(a.min(),b.min())
        high = 1.25*max(a.max(),b.max())
        axis.plot([low,high],[low,high],color="#637282",ls="--",lw=1)
        axis.scatter(a,b,c=np.where(b<a,"#00796b","#bb4a25"),s=28,alpha=.8)
        axis.set(xscale="log",yscale="log",xlim=(low,high),ylim=(low,high),
                 xlabel="Fixed drag error (km)",ylabel="Learned density error (km)")
        axis.set_title(f"{name}   ·   {len(a)} matched objects",loc="left",fontsize=12)
        axis.grid(alpha=.2)
        axis.set_axisbelow(True)
        axis.spines[["top","right"]].set_visible(False)
    fig.suptitle("30-day position error on additional held-out fragments",fontsize=17,y=.96)
    fig.text(.5,.07,"Each dot represents one fragment. Teal points below the diagonal favour learned density. Both axes use log scales.",
             ha="center",fontsize=10)
    fig.savefig(base/"three-events-30d.png",dpi=150)
    fig.savefig(base/"three-events-30d.pdf")
    plt.close(fig)


if __name__=="__main__":
    main()
