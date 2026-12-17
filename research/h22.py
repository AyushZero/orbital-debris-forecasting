"""Checkpoint H22 temporal sensitivity tests on existing launches."""
from unittest.mock import patch
import sys
from threadpoolctl import threadpool_limits
from research import h21,h22_history,h22_model
from research.h22_audit import ROOT,SOURCES,Path,load,read,digest,seal,verify,INITIAL
from research.h22_history import log

TEST=ROOT/"shifted"
DATES={s:list(range(s,s+320,40)) for s in (24,34,44,49)}


def main(action):
    with patch.object(h21,"ROOT",TEST),patch.object(h21,"DATES",DATES):
        if action=="freeze":
            verify(ROOT/"audit.json")
            TEST.mkdir(exist_ok=True)
            if not (TEST/"audit.csv").exists():
                h21.copyfile(INITIAL/"audit.csv",TEST/"audit.csv")
            h21.freeze()
            paths=[Path(__file__),Path("H22_PROTOCOL.md"),ROOT/"audit.json",ROOT/"history-summary.csv",
                   *[Path("research/"+m+".py") for m in ("h22_model","h22_history","h22_audit",
                      "h21_diagnostics","h21_gate","h21","rolling_sgp4","calendar_data","sgp4_states")]]
            for c,src in SOURCES.items():
                paths.extend([TEST/c/"protocol.json",ROOT/"history"/(c+".json"),src/"2024/elements.csv"])
            seal(ROOT/"inputs.json",{p.as_posix():digest(p) for p in paths})
            log("H22c Sealed protocol, model and shifted schedules. Next python -m research.h22 train.")
            return
        verify(ROOT/"inputs.json")
        if action=="train":
            for c in SOURCES:
                h22_model.generate(c)
            models,latest=h22_model.fit()
            log(f"H22c Trained {len(models)} models. {read(h22_model.TRAIN/'manifest.json')}")
            return
        if not (h22_model.TRAIN/"manifest.json").exists():
            raise RuntimeError("Complete train first")
        h21.run(action)
        h22_history.cache(TEST/"history",SOURCES[action],action,[TEST/action])
        log(f"H22d {action} shifted forecasts, replay and history saved.")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        main(sys.argv[1])
