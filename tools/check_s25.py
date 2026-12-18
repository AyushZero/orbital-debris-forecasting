"""Check the shipped guide and demo results, optionally rerunning all three CLIs."""
import argparse
import csv
import json
import math
from pathlib import Path
import re
import subprocess
import sys

root = Path("results/s25-v1")


def rows(stage):
    with Path(f"results/s{stage}-v1/report/summary.csv").open() as f:
        return list(csv.DictReader(f))


def read(name):
    return Path(name).read_text(encoding="utf-8-sig")


def run_example(module, *args):
    print(f"Running {module} ...", flush=True)
    output = subprocess.check_output([sys.executable, "-m", "research."+module, *args])
    return json.loads(output)


def check(run=False):
    guide = read("PROJECT_REPORT.md")
    paper = read("PAPER_DRAFT.md") if Path("PAPER_DRAFT.md").is_file() else None
    docs = ["S25_REVIEW.md","PROJECT_REPORT.md","GETTING_STARTED.md"]
    if paper is not None:
        docs.append("PAPER_DRAFT.md")
    for name in docs:
        for target in re.findall(r"\]\(([^)]+)\)",read(name)):
            if "://" not in target and not target.startswith("#"):
                assert Path(target.split("#")[0]).exists(),target
    for r in rows(13):
        if r["group"]=="all" and r["method"] in ("raw","coupled","short-joint"):
            v = f"{float(r['median']):,.2f}"
            assert (paper is None or v in paper) and v in guide,v
    for r in rows(22):
        if r["group"]=="all" and r["horizon"]=="30":
            for key in ("median","mean","p90"):
                v = f"{float(r[key]):,.2f}"
                assert paper is None or v in paper,v
                if key=="median" and r["method"]!="wide":
                    assert v in guide,v
    selected = next(r for r in rows(20) if r["group"]=="all"
                    and r["panel"]=="full" and r["method"]=="selected")
    assert round(float(selected["median"]),2)==144.69
    for r in rows(25):
        if r["method"] in ("coupled","both"):
            assert f"{float(r['median']):,.2f}" in guide
            if r["panel"]=="full":
                assert f"{float(r['p90']):,.2f}" in guide
    if run:
        orbit = run_example("propagation","examples/orbit.json","--sensitivity","64")
        release = run_example("breakup","examples/release_observations.json","--refine-outliers")
        passage = run_example("encounter","examples/encounter.json")
    else:
        orbit,release,passage = [json.loads(read(root/"demo"/(s+".json")))
                                 for s in ("isolated","breakup","encounter")]
    assert orbit["fit"]=="ok" and orbit["coupled_bounds_hit"]==["area"]
    for k in ("coupled","guarded_s13"):
        assert len(orbit[k]["states"])==4 and not orbit[k]["unavailable_days"]
    for key,sd in (("0.0",10.70),("0.5",17.65)):
        r = orbit["density_sensitivity"]["by_daily_correlation"][key][-1]
        assert r["valid"]==64 and round(r["along_sd_km"],2)==sd
    assert math.isclose(release["release_seconds"],44.926,abs_tol=.001)
    assert not (release["fallback"] or release["failed_fits"] or release["failed_refinements"])
    assert math.isclose(passage["tca_s"],103.25,abs_tol=1e-6)
    assert passage["finite_window"]["hits"]==6019
    assert passage["finite_window"]["samples"]==65536
    print("Guide, summary values and three examples verified.", "Live run." if run else "Saved outputs.")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true",help="Run all examples instead of reading saved JSON")
    if not __debug__:
        parser.error("Run without Python optimization to enable verification")
    check(parser.parse_args().run)
