"""Later-year companion, run only after H20 transfer."""
import sys
from unittest.mock import patch
import numpy as np
from research import h19_transfer,h20_transfer,h21_report as report
from research.h21 import ROOT, Path, SOURCES, DATES, read, load, seal, verify, digest, h12, col
from research.h21_diagnostics import stress, DEST as DIAG
from research.h21_gate import DEST as GATE, DATES as SHIFT
from research.h17_transfer import DATES as FUTURE

DEST = ROOT/"transfer"


def main(action):
    DEST.mkdir(exist_ok=True)
    weather = read(h12.CLEAN/"weather.json")
    src,ref = h19_transfer.DEST,h20_transfer.DEST
    paths = [Path(__file__),src/"inputs.json",ref/"inputs.json",ROOT/"complete.json",
             GATE/"inputs.json",GATE/"complete.json",GATE/"original/complete.json",DIAG/"complete.json",
             h12.CLEAN/"weather.json",Path("research/h21.py"),Path("research/h17.py"),
             Path("research/h17_transfer.py")]
    if action=="rehearse":
        for p in paths:
            if p.name in ("inputs.json","complete.json"):
                verify(p)
        count = 0
        for folder,starts,expected in [(ROOT,DATES,GATE/"original"),(GATE,SHIFT,GATE)]:
            table = load(expected/"predictions.csv")
            for c in SOURCES:
                for s in starts:
                    file = folder/c/str(s)/"predictions.csv"
                    verify(file.parent/"complete.json")
                    rows = load(file)
                    target = [r for r in table if r["cohort"]==c and int(r["start"])==s]
                    key = lambda r:(r["group"],r["id"],int(r["day"]))
                    rows.sort(key=key)
                    target.sort(key=key)
                    assert list(map(key,rows))==list(map(key,target))
                    methods,_ = stress(rows,2025,weather)
                    old = h20_transfer.radii(rows,2025,weather)
                    for m in ("solar95","peak95"):
                        np.testing.assert_allclose(methods[m],old[m],rtol=1e-13)
                    for m,x in methods.items():
                        if m!="stress":
                            np.testing.assert_allclose(x,col(target,m),rtol=1e-13)
                    count += len(rows)
        for d in FUTURE:
            stress([dict(day=d,blend=1,fixed=1)],2026,weather)
        print(count,"matched historical rows. Weather present for",len(FUTURE),"future cutoffs.")
        seal(DEST/"inputs.json",{p.as_posix():digest(p) for p in paths})
        return
    verify(DEST/"inputs.json")
    for folder in (src,ref):
        verify(folder/"complete.json")
    tables = dict(summary=[],predictions=[],windows=[])
    groups = [r["group"] for r in load(src/"summary.csv") if r["method"]=="floor"]
    assert len(groups)==len(set(groups))==9
    for g in groups:
        rows,old = load(src/f"{g}.csv"),load(ref/f"{g}.csv")
        assert [(r["id"],r["day"]) for r in rows]==[(r["id"],r["day"]) for r in old]
        assert set(col(rows,"day"))<=set(FUTURE)
        methods,_ = stress(rows,2026,weather)
        for m in ("fixed","solar95","peak95"):
            np.testing.assert_allclose(methods[m],col(old,m),rtol=1e-13)
        with patch.object(report,"radii",stress):
            report.evaluate(rows,2026,weather,dict(cohort="H16-2026",group=g,start=FUTURE[0]),tables)
    report.finish(DEST,tables,[DEST/"inputs.json",src/"complete.json",ref/"complete.json"])


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["run"],["rehearse"]):
        raise ValueError("Use rehearse or run with assertions")
    main(sys.argv[1])
