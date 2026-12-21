from research.storm_inventory import ROOT,YEARS,read,lock,ProcessPoolExecutor
from research.triad_prepare import build,profile,observed,Satrec,DAY,torch,digest,Path


if __name__=="__main__":
    torch.set_num_threads(1)
    lock(ROOT/"inputs.json",{str(f):digest(f) for f in (Path(__file__),Path("research/storm_inventory.py"),Path("research/triad_prepare.py"))})
    with ProcessPoolExecutor(4) as pool:
        for y in YEARS:
            path=ROOT/f"geometry-{y}.json"
            if path.exists():
                continue
            rows=sorted([r for r in read(ROOT/f"arcs-{y}.json") if r["targets"]],key=lambda r:r["day"])
            for block in sorted({(int(observed(Satrec.twoline2rv(*r["tle"][-1]))[0]//DAY)-i)//15 for r in rows for i in range(1,16)}):
                profile(block*15)
            print(y,len(rows),flush=True)
            table=[r for g in pool.map(build,rows,chunksize=4) for r in g]
            lock(path,table)
            print(len(table),flush=True)

