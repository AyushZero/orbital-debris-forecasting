"""Render the primary encoder tables and sensitivity checks from saved results."""
import csv
import hashlib
import json
from pathlib import Path

ROOT=Path("results/area-v2")
OUT=ROOT/"report"
EVENTS={"noaa17":"NOAA 17","yunhai":"Yunhai 1-02","cz6a":"CZ-6A","resurs-late":"Resurs O1 (late)"}


def read(name):
    with (OUT/(name+".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def render():
    receipt=json.loads((OUT/"complete.json").read_text())
    for p,h in receipt["sha256"].items():
        assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
    rows={r["event"]:r for r in read("common")}
    assert set(rows)==set(EVENTS)
    cols="sgp4 encoder prior shared scalar ensemble guard_scalar guard_ensemble".split()
    lines=["### Matched 30-day results",
           "",
           "Each entry is the median discrepancy in kilometres on the intersection of all ten methods. Guarded columns shrink the correction toward the energy prior. The [full table](results/area-v2/report/common.csv) also includes fixed drag and the original joint model. The [coverage table](results/area-v2/report/coverage.csv) gives failures, 90th percentiles and maxima.",
           "",
           "| Sample | Scored / eligible | SGP4 | Original encoder | Energy prior | Shared | 4× | V2 | Guarded 4× | Guarded V2 |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for event,label in EVENTS.items():
        r=rows[event]
        values=" | ".join(f"{float(r[k]):,.2f}" for k in cols)
        lines.append(f"| {label} | {r['common']} / {r['attempted']} | {values} |")
    lines+=["","### Does the learned multiplier help?",
            "",
            "The contrast is the V2 median minus the 4× median on pairwise matches. Negative values favour V2. The central 95% range uses 5,000 paired within-group bootstrap resamples with seed 42. Each draw recomputes both medians. The final column instead takes the median of individual differences. These quantities can differ in sign. Ranges condition on the fitted weights and do not account for shared weather, exploratory selection or multiple comparisons.",
            "",
            "| Sample | V2 wins / paired | Difference of medians (km) | Central 95% (km) | Median paired change (km) |",
            "|---|---:|---:|---:|---:|"]
    contrasts=read("contrasts")
    for event,label in EVENTS.items():
        r,=[r for r in contrasts if r["event"]==event and r["model"]=="ensemble" and r["baseline"]=="scalar"]
        diff,lo,hi,paired=[float(r[k]) for k in ("difference","low","high","median_paired_change")]
        lines.append(f"| {label} | {r['wins']} / {r['n']} | {diff:+,.2f} | [{lo:+,.2f}, {hi:+,.2f}] | {paired:+,.2f} |")
    lines+=["","[All paired comparisons](results/area-v2/report/contrasts.csv) and [area distributions](results/area-v2/report/areas.csv) are available with the [validation reassignment control](results/area-v2/report/specificity.csv).",
            "","![Seed variation and effective-area comparisons](results/area-v2/report/comparison.png)",
            "","Figure. Panel A shows each seed on the supplementary cohort. Panel B compares four area adjustments against the energy prior. Both panels use event-specific matched samples. [Vector figure](results/area-v2/report/comparison.pdf)."]
    return "\n".join(lines)


def main():
    path=Path("PAPER_DRAFT.md")
    src=path.read_text(encoding="utf-8")
    begin="<!-- area2-results -->"
    end="<!-- end-area2-results -->"
    if begin not in src:
        assert src.count("## 14. Conclusion")==1 and end not in src
        src=src.replace("## 14. Conclusion",begin+"\n"+end+"\n\n## 14. Conclusion")
    assert src.count(begin)==src.count(end)==1 and src.index(begin)<src.index(end)
    updated=src.split(begin)[0]+begin+"\n"+render()+"\n"+end+src.split(end)[1]
    if src!=updated:
        tmp=path.with_suffix(".md.tmp")
        tmp.write_text(updated,encoding="utf-8")
        tmp.replace(path)


if __name__=="__main__":
    main()
