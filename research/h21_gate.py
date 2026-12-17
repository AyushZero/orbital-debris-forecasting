"""Separate post hoc experiment. Keep the initial H21 outputs immutable."""
from contextlib import ExitStack
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from research import h21, h21_report as report
from research.h21 import ROOT, h12, Path, patch, seal, digest, verify, col, log

DEST = ROOT/"gate"
DATES = {s:list(range(s,s+320,40)) for s in (27,37,47)}


def gated(rows,year,weather):
    methods,scales = h21.radii(rows,year,weather)
    for day,f in scales.items():
        t = int(h12.utc(year)/86400)+day
        old = np.mean([weather[str(i)][0] for i in range(t-31,t-10)])
        extreme = np.clip((f["ratio"]-1.45)/.30,0,1)
        gate = max(np.clip((old-150)/30,0,1),extreme)
        extra = max(gate*f["shoulder"],extreme*(f["peak"]-1))
        f.update(old=old,gate=gate,multiplier=(1+gate*(f["solar"]-1))*(1+extra))
    floor = np.maximum(col(rows,"blend"),.95*methods["fixed"])
    methods["gated"] = floor*np.array([scales[d]["multiplier"] for d in col(rows,"day")])
    return methods,scales


def main(action):
    with ExitStack() as stack:
        for module in (h21,report):
            stack.enter_context(patch.object(module,"ROOT",DEST))
            stack.enter_context(patch.object(module,"DATES",DATES))
        stack.enter_context(patch.object(report,"radii",gated))
        receipt = DEST/"inputs.json"
        if action=="freeze":
            verify(ROOT/"complete.json")
            DEST.mkdir(exist_ok=True)
            if not (DEST/"audit.csv").exists():
                h21.copyfile(ROOT/"audit.csv",DEST/"audit.csv")
            assert digest(DEST/"audit.csv")==digest(ROOT/"audit.csv")
            h21.freeze()
            paths = [ROOT/"complete.json",Path(__file__),Path("H21_FOLLOWUP.md"),
                     *(DEST/c/"protocol.json" for c in h21.SOURCES)]
            seal(receipt,{p.as_posix():digest(p) for p in paths})
            return
        verify(receipt)
        if action=="report":
            report.main()
            tables = dict(summary=[],windows=[],predictions=[])
            weather = h21.read(h12.CLEAN/"weather.json")
            for c in h21.SOURCES:
                for start in h21.STARTS:
                    folder = ROOT/c/str(start)
                    verify(folder/"complete.json")
                    rows = h21.load(folder/"predictions.csv")
                    for g in sorted({r["group"] for r in rows}):
                        report.evaluate([r for r in rows if r["group"]==g],2025,weather,
                                        dict(cohort=c,start=start,group=g),tables)
            back = DEST/"original"
            back.mkdir(exist_ok=True)
            report.finish(back,tables,[receipt,DEST/"complete.json"])
            return
        h21.run(action)
        log(f"H21 follow-up {action} starts 27, 37, 47 saved.")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        main(sys.argv[1])
