"""Create an empty experiment workspace alongside the frozen report snapshot."""
from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[1]
run = root / "runs" / "local"
if run.exists():
    raise SystemExit(f"Already exists. Resume from {run} without copying over checkpoints.")
run.mkdir(parents=True)
shutil.copytree(root / "examples", run / "examples")
for package in ("debris", "research", "tests"):
    for src in (root / package).rglob("*"):
        if src.suffix in {".py", ".ipynb", ".ps1"}:
            dst = run / src.relative_to(root)
            dst.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(src, dst)
for src in [*root.glob("*.md"), *root.glob("requirements*.txt")]:
    if src.name[0].isupper() or src.suffix == ".txt":
        shutil.copyfile(src, run / src.name)
(run / "data/raw/space-track").mkdir(parents=True)
(run / "results").mkdir()
print(f"Run experiments from {run}. Keep downloads and checkpoints there.")
