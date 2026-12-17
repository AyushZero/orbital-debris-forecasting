"""Regenerate the results section from verified object-level data."""
from pathlib import Path
import numpy as np
from research.verify_stage import check, records

START = "<!-- matched-results -->"
END = "<!-- end-matched-results -->"


def build():
    verified = check()
    rows = ["| Event | Scored / selected | Fixed | Learned | SGP4 | Wins vs fixed | Wins vs SGP4 |",
            "|---|---:|---:|---:|---:|---:|---:|"]
    gaps = ["| Event | Learned − fixed | 95% range | Learned − SGP4 | 95% range |",
            "|---|---:|---:|---:|---:|"]
    diagnostics = ["| Event | Fixed phase (°) | Learned phase (°) | Fixed radius (km) | Learned radius (km) |",
                   "|---|---:|---:|---:|---:|"]
    totals = np.zeros(4, dtype=int)
    for fold,name in zip(("fengyun","both2009","cosmos1408"),("Fengyun-1C","2009 collision","Cosmos-1408")):
        cases = records(Path("results/extension")/fold/"n64/three-way.csv")
        def column(field):
            return np.array([float(r[field]) for r in cases])
        a,b,c = map(column,("fixed_error_km","density_error_km","sgp4_km"))
        n = verified[fold]["tested"]
        wins = int(sum(b<a)),int(sum(b<c))
        totals += len(b),n,*wins
        rows.append(f"| {name} | {len(b)} / {n} | {np.median(a):,.2f} | {np.median(b):,.2f} | {np.median(c):,.2f} | {wins[0]} | {wins[1]} |")
        indices = np.random.default_rng(42).integers(0,len(b),(5000,len(b)))
        line = f"| {name} |"
        for delta in (b-a,b-c):
            lo,hi = np.quantile(np.median(delta[indices],axis=1),[.025,.975])
            line += f" {np.median(delta):,.2f} | [{lo:,.2f}, {hi:,.2f}] |"
        gaps.append(line)
        measures = [np.median(abs(column(model+"_"+key))) for key in ("phase_deg","radius_delta_km") for model in ("fixed","density")]
        diagnostics.append(f"| {name} |"+"".join(f" {v:.2f} |" for v in measures))
    scored,selected,wf,ws = totals
    return "\n".join([START, f"Of {selected} selected objects, {scored} had scores for all three methods. Learned density improved on fixed drag for {wf} objects and on SGP4 for {ws}. The table gives median position discrepancies in kilometres and counts of strict wins.", "",*rows,"",
    "For each fragment we also subtracted each comparator error from the learned error. We report the median paired difference in kilometres and the central 95% of 5,000 within-event bootstrap medians (object resampling with replacement, seed 42). These descriptive ranges condition on fitted weights and observed objects. Shared weather, correlated trajectories and training variation limit inference. They give no prediction intervals for individual orbits.","",*gaps,"",
    "As a post hoc diagnostic, we computed medians of absolute phase and geocentric radius differences on the same fragments. Small radial discrepancies can coexist with large angular offsets.","",*diagnostics,END])


if __name__ == "__main__":
    path = Path("PAPER_DRAFT.md")
    draft = path.read_text(encoding="utf8")
    before,after = draft.split(START)
    _,after = after.split(END)
    table = build()
    temp = path.with_suffix(".md.tmp")
    temp.write_text(before+table+after, encoding="utf8")
    temp.replace(path)
    print("Updated manuscript tables")
