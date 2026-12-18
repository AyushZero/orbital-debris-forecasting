"""Free forecasts from locked S09b states only."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from research.s09_arcs import (ROOT,track,orbit,evaluate,setup,read,load,receipt,atomic,g,
                               METHODS,save_csv,log,prefix)


def one(job):
    panel,row = job
    folder = ROOT/panel
    k = row["id"]
    p = folder/"scores"/(k+".json")
    if p.exists():
        return read(p)
    r = read(folder/(k+".json"))
    assert r["id"]==k and row["cloud"]==r["cloud"] and r["origin"]==float(row["origin"])
    x = track(row["cloud"],k)
    i = prefix(x)[0]
    targets = {}
    for h in (7,30):
        j = orbit.label(x,i,h)
        assert (j is not None)==bool(int(row[f"match{h}"]))
        if j is not None:
            targets[h] = x[j]
    scores = evaluate(r,x[:i+1],targets,*setup())
    atomic(p,scores)
    return scores


def main():
    for panel in ("collision","transfer"):
        for phase in ("inputs","complete"):
            g.verify(ROOT/panel/(phase+".json"))
    g.verify(ROOT/"selection/inputs.json")
    g.verify(ROOT/"selection/locked.json")
    coverage = {r["id"]:r for r in load(ROOT/"selection/coverage.csv")}
    with ProcessPoolExecutor(5) as pool:
        for panel in ("collision","transfer"):
            folder = ROOT/panel/"scores"
            folder.mkdir(exist_ok=True)
            receipt(folder/"inputs.json",[Path(__file__),ROOT/panel/"complete.json",
                                         Path("research/catalogue_reference.py"),ROOT/"selection/complete.json"])
            if (folder/"complete.json").exists():
                g.verify(folder/"complete.json")
                continue
            rows = [coverage[r["id"]] for r in load(ROOT/"selection"/(panel+".csv"))]
            table = []
            for i,(r,scores) in enumerate(zip(rows,pool.map(one,[(panel,r) for r in rows])),1):
                assert all(s["id"]==r["id"] for s in scores)
                for h in (7,30):
                    assert tuple(s["method"] for s in scores if s["horizon"]==h)==(
                            METHODS if int(r[f"match{h}"]) else ())
                table.extend(scores)
                if i%32==0:
                    log(f"S09b4 {panel} {i}/64 checked.")
            save_csv(folder/"individual.csv",table)
            receipt(folder/"complete.json",[folder/"inputs.json",folder/"individual.csv",
                                           *[folder/(r["id"]+".json") for r in rows]])
            log(f"S09b4 {panel} verified {len(table)} scores with {sum(s['failed'] for s in table)} failures.")


if __name__=="__main__":
    main()
