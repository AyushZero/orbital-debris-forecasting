"""Post hoc two-sided stress rule and descriptive diagnostics. Future weather is report-only."""
from unittest.mock import patch
import numpy as np
from research import h21_report as report
from research.h21_gate import gated, DEST as GATE
from research.h21 import ROOT, Path, read, load, verify, digest, seal, save_csv, h12, col, SOURCES, DATES
from research.h21_gate import DATES as SHIFT

DEST = ROOT/"diagnostics"


def stress(rows,year,weather):
    methods,scales = gated(rows,year,weather)
    for d,f in scales.items():
        t = int(h12.utc(year)/86400)+d
        ap = np.array([weather[str(i)][1] for i in range(t-10,t-3)])
        if not np.all(np.isfinite(ap)&(ap>=0)):
            raise ValueError("Invalid historical Ap")
        rise = np.clip((1/f["trend"]-1.10)/.20,0,1)
        active = np.clip((ap.mean()-15)/10,0,1)
        f.update(ap=ap.mean(),stress=max(1+f["extra"],f["peak"],1+.5*rise*active))
    methods["stress"] = methods["solar95"]*np.array([scales[d]["stress"] for d in col(rows,"day")])
    return methods,scales


def main():
    DEST.mkdir(exist_ok=True)
    weather = read(h12.CLEAN/"weather.json")
    tables = dict(summary=[],predictions=[],windows=[],weather=[])
    paths = [Path(__file__),Path(report.__file__),Path("research/h21_gate.py")]
    for folder,starts,label in [(ROOT,DATES,"initial"),(GATE,SHIFT,"shift")]:
        verify(folder/"complete.json")
        paths.append(folder/"complete.json")
        for start,dates in starts.items():
            for c in SOURCES:
                src = folder/c/str(start)
                verify(src/"complete.json")
                rows = load(src/"predictions.csv")
                for g in sorted({r["group"] for r in rows}):
                    with patch.object(report,"radii",stress):
                        report.evaluate([r for r in rows if r["group"]==g],2025,weather,
                                        dict(cohort=c+"-"+label,start=start,group=g),tables)
            for d in dates:
                t = int(h12.utc(2025)/86400)+d
                b = [r for r in tables["windows"] if r["day"]==d]
                stats = dict(day=d,start=start)
                for key,a,z in (("known",-10,-3),("excluded",-3,0),("future",0,7)):
                    flux,ap = np.mean([weather[str(i)][:2] for i in range(t+a,t+z)],axis=0)
                    stats[key+"_flux"],stats[key+"_ap"] = flux,ap
                for m in ("solar95","peak95","bounded","stress"):
                    wins = [r for r in b if r["method"]==m]
                    for k in ("coverage","loss"):
                        stats[m+"_"+k] = np.mean([r[k] for r in wins])
                tables["weather"].append(stats)
    report.finish(DEST,tables,paths)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
