"""Generate manuscript tables from verified results. Safe to update one section at a time."""
from pathlib import Path
import argparse
import numpy as np
from debris.prepare import atomic
from debris.report import read
from research.tle_pool import records
from research.encoder_analysis import EVENTS,DEST
from research.verify_transfer import DEST as EXTERNAL
from research.catalogue_reference import save_csv

NAMES=dict(fengyun="Fengyun-1C",both2009="Joint 2009",cosmos1408="Cosmos-1408",
           noaa17="NOAA 17",yunhai="Yunhai 1-02",cz6a="CZ-6A")
LEARNED=("encoder","joint")
ORDER=("fengyun","both2009","cosmos1408")
LATER=("noaa17","yunhai","cz6a")
MODELS=("fixed","density","encoder","joint","sgp4")


def replace(section,body):
    draft=Path("PAPER_DRAFT.md")
    text=draft.read_text(encoding="utf8")
    mark=f"<!-- {section}-results -->"
    stop=f"<!-- end-{section}-results -->"
    before,tail=text.split(mark)
    _,after=tail.split(stop)
    temp=draft.with_suffix(".partial")
    temp.write_text(before+mark+"\n"+body.strip()+"\n"+stop+after,encoding="utf8")
    temp.replace(draft)


def external():
    assert read(EXTERNAL/"complete.json")["rows"]==72
    verified=records(EXTERNAL/"verified.csv")
    lines=["Median three-dimensional position errors in kilometres use the common successful cases in each row. The final column gives the number of individual cases in which the joint model improved on fixed drag.",
        "","| Event | Days | Matched / eligible | Fixed | Density | Encoder | Joint | Orbit decay | SGP4 | Joint wins |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for h in ("30","7"):
        for event in LATER:
            d={r["model"]:r for r in verified if r["event"]==event and r["scope"]=="all" and r["days"]==h}
            j=d["joint"]
            values=" | ".join(f"{float(d[k]['median_km']):,.2f}" for k in (*MODELS[:4],"energy","sgp4"))
            lines.append(f"| {NAMES[event]} | {h} | {j['matched']} / {j['eligible']} | {values} | {j['wins_fixed']} |")
    lines.extend(["","For the 30-day comparison we resampled matched objects with replacement within each event 5,000 times (seed 42). The ranges describe the change in the median error conditional on these weights. Each model shares training data and weather across fragments. These ranges cannot capture the variation across new training runs or new events.","",
        "| Event | Joint − fixed median change (km) | Central 95% (km) | Joint wins vs SGP4 | Complete-window cases |",
        "|---|---:|---:|---:|---:|"])
    for event in LATER:
        row={r["scope"]:r for r in verified if r["event"]==event and r["model"]=="joint" and r["days"]=="30"}
        a=row["all"]
        lines.append(f"| {NAMES[event]} | {float(a['median_change_km']):+.2f} | [{float(a['low']):.2f}, {float(a['high']):.2f}] | {a['wins_sgp4']} / {a['matched']} | {row['complete_window']['matched']} |")
    lines.extend(["","[All numerical failures, available-case errors, paired differences, and complete-window results](results/transfer-audit/verified.csv) reproduce the comparison across both lead times."])
    replace("transfer","\n".join(lines))


def internal():
    assert read(DEST/"complete.json")==dict(models=2,folds=5,rows=36)
    summary=records(DEST/"summary.csv")
    matched=records(DEST/"matched.csv")
    lines=["Median position errors at 30 days in kilometres, restricted to the common intersection of the five models, are shown below. This intersection can differ from those in Sections 6 and 9.","",
           "| Event | Matched | Fixed | Density | Encoder | Joint | SGP4 | Joint wins vs fixed |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for e in ORDER:
        cases=[r for r in matched if r["fold"]==e]
        assert len(cases)==len({r["id"] for r in cases})
        d={r["model"]:r for r in summary if r["event"]==e}
        for k in MODELS:
            assert len(cases)==int(d[k]["n"])
            assert np.isclose(np.median([float(r[k]) for r in cases]),float(d[k]["median_km"]))
        values=" | ".join(f"{float(d[k]['median_km']):,.2f}" for k in MODELS)
        lines.append(f"| {NAMES[e]} | {len(cases)} | {values} | {d['joint']['wins_fixed']} |")
    lines.extend(["","The training-median control uses a separate paired intersection for each variant. The last column is the median individual error minus its control error, computed within each pair. Area estimates are in m²/kg. The spread is the population standard deviation divided by the mean across eligible held-out prefixes.","",
        "| Event | Variant | Prefixes | Median area | Spread | Control area | Individual wins | Paired change (km) |",
        "|---|---|---:|---:|---:|---:|---:|---:|"])
    audit=[]
    for e in ORDER:
        for k in LEARNED:
            folder=DEST/k/e
            v=read(folder/"complete.json")
            a=read(folder/"constant/complete.json")
            scores=records(folder/"scores.csv")
            control=records(folder/"constant/scores.csv")
            assert len(scores)==len(control)==64
            assert [r["id"] for r in scores]==[r["id"] for r in control]
            pairs=[(r,s) for r,s in zip(scores,control) if r["status"]==s["status"]=="paired"]
            assert all(r["epoch"]==s["epoch"] for r,s in pairs)
            delta=np.array([float(r[k+"_error_km"])-float(s["constant_error_km"]) for r,s in pairs])
            assert len(pairs)==a["matched"] and np.isclose(np.median(delta),a["median_paired_delta"]) and sum(delta<0)==a["wins"]
            areas=records(folder/"areas.csv")
            assert len(areas)==v["eligible"] and all(float(t["area"])>0 for t in areas)
            audit.append(dict(event=e,variant=k,selected=64,short=sum(r["status"]=="short_prefix" for r in scores),
                missing=sum(r["status"]=="missing" for r in scores),individual_failed=sum(r["status"].startswith("failed") for r in scores),
                control_failed=sum(r["status"].startswith("failed") for r in control),pairs=len(pairs),wins=a["wins"],
                saturated=v["saturated"],p05=v["p05"],median=v["median"],p95=v["p95"]))
            lines.append(f"| {NAMES[e]} | {k.capitalize()} | {v['eligible']:,} | {v['median']:.5f} | {v['cv']:.2%} | {a['area']:.5f} | {a['wins']}/{a['matched']} | {a['median_paired_delta']:+.2f} |")
    save_csv(DEST/"coverage.csv",audit)
    lines.extend(["","[Coverage, failures and saturation counts](results/ablation-seed0/coverage.csv) accompany the [paired object scores](results/ablation-seed0/matched.csv)."])
    replace("encoder","\n".join(lines))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("section",choices=("external","internal"))
    args=parser.parse_args()
    (internal if args.section=="internal" else external)()
