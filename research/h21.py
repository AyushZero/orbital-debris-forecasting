"""H21 historical forecasts and bounded flux adjustments."""
from shutil import copyfile
from unittest.mock import patch
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from research import h16, h17, h18, h20, h16_model, h20_report, h20_stress
from research.h18 import Path, read, load, seal, verify, digest, save_csv, log, h12, col, replay
from research.h21_audit import ROOT

SOURCES = {"H20":h20.ROOT, "H16":h16.ROOT}
STARTS = (22,32,42,48)
DATES = {s:list(range(s,s+320,40)) for s in STARTS}


def factors(weather, cutoff):
    p, peak = h17.peak_factor(weather,cutoff)
    f = np.array([weather[str(i)][0] for i in range(cutoff-31,cutoff-3)])
    d = f[:-7].mean()/f[-7:].mean()
    shoulder = np.clip(.25*(p-1.12),0,.10)*(.5+.5*np.clip((d-1)/.15,0,1))
    rise = np.clip(.25*(1/d-1.08),0,.06)
    return dict(ratio=p,trend=d,solar=np.clip(np.sqrt(d),1,1.15),peak=peak,
                shoulder=shoulder,rise=rise,extra=max(shoulder,rise))


def radii(rows,year,weather):
    days = col(rows,"day")
    scales = {int(d):factors(weather,int(h12.utc(year)/86400)+int(d)) for d in set(days)}
    def scale(key):
        return np.array([scales[d][key] for d in days])
    b,x = col(rows,"blend"),col(rows,"fixed")
    base = np.maximum(b,.95*x)*scale("solar")
    return dict(fixed=x,solar95=base,peak95=base*scale("peak"),
                shoulder=base*(1+scale("shoulder")),bounded=base*(1+scale("extra")),
                selective=base*(1+scale("extra")*np.clip((1.25-b/x)/.25,0,1))),scales


def freeze():
    h20_report.verify_freeze()
    h16_model.verify_freeze()
    verify(h18.ROOT/"complete.json")
    for name,src in SOURCES.items():
        out = ROOT/name
        paths = [Path(p) for p in [__file__,h17.__file__,h18.__file__,h16_model.__file__,
                 "H21_PROTOCOL.md","research/h14_followup.py","research/h12.py",
                 "research/h21_audit.py",ROOT/"audit.csv",h18.FIXED,src/"freeze.json",
                 src/"2025/forecast-inputs.json",src/"2025/elements.csv",h12.CLEAN/"weather.json"]]
        groups = read(src/"selected.json")["groups"]
        for rel in ["members.csv","selected.json","inventory.csv","2025/extract.json"]+[
                f"2024/{g}-calibration.json" for g in groups]:
            dst = out/rel
            dst.parent.mkdir(exist_ok=True,parents=True)
            if not dst.exists():
                copyfile(src/rel,dst)
            assert digest(dst)==digest(src/rel)
            paths.extend([src/rel,dst])
        seal(out/"protocol.json",{p.as_posix():digest(p) for p in paths})


def run(name):
    out,src = ROOT/name,SOURCES[name]
    verify(out/"protocol.json")
    if (out/"complete.json").exists():
        verify(out/"complete.json")
        return
    model,latest = h18.train()
    with patch.object(h17,"ROOT",out),patch.object(h17,"OLD",src),patch.object(
            h17,"DAYS",sorted(sum(DATES.values(),[]))):
        h17.score()
    groups = read(src/"selected.json")["groups"]
    with patch.object(h16_model,"ROOT",out),patch.object(h12,"OUT",src):
        rows = [r for g in groups for r in h16_model.observations(g,2025)]
        check = replay(2025,rows,h12.tracks(2025))
        save_csv(out/"replay.csv",[check])
    with patch.object(h18,"ROOT",out),patch.object(h18,"OLD",src),patch.object(h16_model,"ROOT",src):
        for start,dates in DATES.items():
            h18.evaluate(start,dates,out,model,latest,read(h18.FIXED)["constant"])
    files = [out/"replay.csv",out/"protocol.json",*out.glob("*/complete.json"),*(out/"2025").glob("*.*")]
    seal(out/"complete.json",{p.as_posix():digest(p) for p in files})
    log(f"H21c {name} complete, replay {check}. All four schedules cached.")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        action = sys.argv[1]
        freeze() if action=="freeze" else run(action)
