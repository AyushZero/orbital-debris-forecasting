"""Bounded S23 follow-up on unchanged locked inputs. Score with s23_compare."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from research import release_solver as solver
from research.s23_study import JOBS,ROOT,o,seal

DEST = ROOT/"initialized"
RUNS = [(s,p,robust) for s,p in JOBS for robust in ([False,True] if p=="contaminated" else [False])]


def name(job):
    s,p,b = job
    return f"{s}-{p}-{'robust' if b else 'linear'}"


def one(job):
    s,p,robust = job
    path = DEST/(name(job)+".json")
    receipt = path.with_suffix(".sha.json")
    if receipt.exists():
        o.g.verify(receipt)
        return
    result = solver.reconstruct(o.read(ROOT/f"{s}-{p}.json"),robust)
    o.atomic(path,result)
    o.receipt(receipt,[DEST/"inputs.json",path])
    print(name(job),result["failed_fits"],flush=True)


def main():
    DEST.mkdir(exist_ok=True)
    paths = [ROOT/"inputs.json",ROOT/"locked.json"]
    for p in paths:
        o.g.verify(p)
    seal(DEST/"inputs.json",paths+[Path(__file__),Path(solver.__file__),Path("S23_FOLLOWUP.md")])
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(one,RUNS))
    seal(DEST/"complete.json",[DEST/"inputs.json",*[DEST/(name(j)+".sha.json") for j in RUNS]])
    o.log("S23a2 locked 288 revised fits with identical synthetic inputs.")


if __name__=="__main__":
    main()
