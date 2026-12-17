"""Read-only checks for the review notebook, replication and paper."""
import contextlib
import csv
import io
import json
from pathlib import Path
import re
from urllib.parse import unquote
import matplotlib
matplotlib.use("Agg")
import nbformat
from research.area2_paper import ROOT, OUT, render


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    pilot=Path("results/pilot-compiled-v1")
    with (pilot/"audit.csv").open(newline="") as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==len({r["job"] for r in rows})==100
    assert sum(int(r["updates"]) for r in rows)==2400
    assert all(int(r["failed_arcs"])==int(r["failed_endpoints"])==0 for r in rows)
    assert json.loads((pilot/"supplement/complete.json").read_text())["matched"]==135
    assert json.loads((ROOT/"noaa-steps/complete.json").read_text())["matched"]==106
    assert json.loads((OUT/"complete.json").read_text())["attempted"]==901
    assert render() in Path("PAPER_DRAFT.md").read_text(encoding="utf-8")
    for ext in ("png","pdf"):
        assert (OUT/("comparison."+ext)).stat().st_size>10000
    n=0
    missing=[]
    for path in [*Path(".").glob("*.md"),Path("data/raw/provenance.md")]:
        for url in re.findall(r"\]\(([^)\n]+)\)",path.read_text(encoding="utf-8")):
            if url.startswith(("http:","https:","mailto:","#")):
                continue
            if not (path.parent/unquote(url.split("#")[0])).exists():
                missing.append((str(path),url))
            n+=1
    assert not missing,missing
    print(n,"local documentation links verified")
    book=nbformat.read("research/first-review-pilot.ipynb",as_version=4)
    nbformat.validate(book)
    scope={"__name__":"__main__"}
    cells=[c for c in book.cells if c.cell_type=="code"]
    with contextlib.redirect_stdout(io.StringIO()):
        for i,c in enumerate(cells):
            exec(compile(c.source,f"review cell {i}","exec"),scope)
    print(len(cells),"notebook code cells executed")


if __name__=="__main__":
    main()
