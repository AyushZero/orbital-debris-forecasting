"""Freeze a temporal test and rehearse it against saved H16 predictions."""
from pathlib import Path
import sys
from unittest.mock import patch
import numpy as np
from threadpoolctl import threadpool_limits
from research import h12, h16_model, calendar_data
from research.h17 import OLD, digest, verify, read, load, save_csv, seal, col, log, replay, metrics
from research.h14_followup import pooled

DEST = Path("results/h17-transfer-v1")
INPUTS = Path("results/h17-inputs")
DATES = tuple(range(20,301,40))


def predict(year, batches, manifest, constant):
    # H16 indexes two batches as 2024/2025. Translate the weather clock to the test year.
    origin = h12.utc(year)
    with patch.object(h12,"utc",return_value=origin):
        output, ledger = h16_model.predictions(batches,manifest)
    for methods in output.values():
        methods["constant"] = methods["feedback"]*constant
    return output, ledger


def rehearse():
    DEST.mkdir(exist_ok=True)
    verify(OLD/"protocol.json")
    verify(OLD/"2025"/"forecast-inputs.json")
    manifest = h16_model.verify_freeze()
    constant = float(np.exp(np.log(col(load(OLD/"adjustments.csv"),"joint")).mean()))
    groups = list(manifest["anchors"])
    batches = {(y,g):h16_model.observations(g,y) for g in groups for y in (2024,2025)}
    output, _ = predict(2025,batches,manifest,constant)
    anchors = {}
    paths = [Path(__file__),Path("research/h17.py"),OLD/"protocol.json",OLD/"freeze.json",
             OLD/"adjustments.csv",OLD/"members.csv",INPUTS/"norad-ids.txt",h12.CLEAN/"weather.json"]
    for g in groups:
        reference = load(OLD/f"{g}-predictions.csv")
        for method, x in output[g].items():
            if method != "constant":
                np.testing.assert_allclose(x,col(reference,method),rtol=0,atol=0)
        anchors[g] = pooled(batches[2025,g])
        paths.append(OLD/"2025"/f"{g}.csv")
    assert digest(h12.CLEAN/"weather.json")==read(INPUTS/"weather-check.json")["sha256"]
    seal(DEST/"inputs.json",{p.as_posix():digest(p) for p in paths})
    seal(DEST/"freeze.json",dict(inputs=digest(DEST/"inputs.json"),anchors=anchors,
        training=manifest["training"],constant=constant,dates=list(DATES),
        primary="equal-launch absolute gap from 90 percent, joint versus constant",
        rehearsed=sum(len(batches[2025,g]) for g in groups)))
    print("H16 methods reproduced exactly. Frozen 2026 anchors:",len(anchors))


def run():
    verify(DEST/"inputs.json")
    verify(OLD/"protocol.json")
    manifest = read(DEST/"freeze.json")
    assert digest(DEST/"inputs.json")==manifest["inputs"]
    assert h16_model.verify_freeze()["training"]==manifest["training"]
    ids = {int(k) for k in (INPUTS/"norad-ids.txt").read_text().strip().split(",")}
    members = [r for r in load(OLD/"members.csv") if int(r["id"]) in ids]
    assert len(members)==len(ids)==406
    save_csv(DEST/"members.csv",members)
    with patch.object(h12,"OUT",DEST), patch.object(h12,"DAYS",DATES), patch.object(
            calendar_data,"DAYS",DATES), patch.object(h12,"log",lambda s:log(s.replace("H12","H17"))):
        h12.extract(2026)
        records = h12.tracks(2026)
        timing = h12.timing(2026,members,records)
        save_csv(DEST/"2026"/"timing.csv",timing)
        inventory = []
        for g in manifest["anchors"]:
            matched = [r for r in timing if r["group"]==g and r["status"]=="matched"]
            inventory.append(dict(group=g,ids=len({r["id"] for r in matched}),
                                  **{str(d):sum(r["day"]==d for r in matched) for d in DATES}))
        save_csv(DEST/"inventory.csv",inventory)
        if any(r["ids"]==0 for r in inventory):
            raise ValueError("Missing launch coverage. Check inventory.csv and input completeness.")
        seal(DEST/"selected.json",dict(groups=list(manifest["anchors"]),inventory=digest(DEST/"inventory.csv")))
        h12.forecast(2026)
    batches = {}
    for g in manifest["anchors"]:
        batches[2024,g] = h16_model.observations(g,2025)
        with patch.object(h16_model,"ROOT",DEST):
            batches[2025,g] = h16_model.observations(g,2026)
    rows = [r for g in manifest["anchors"] for r in batches[2025,g]]
    save_csv(DEST/"replay.csv",[replay(2026,rows,records)])
    output, ledger = predict(2026,batches,manifest,manifest["constant"])
    save_csv(DEST/"adjustments.csv",ledger)
    summary, windows = [], []
    for g, methods in output.items():
        rows = batches[2025,g]
        y,days = col(rows,"sgp4"),col(rows,"day")
        save_csv(DEST/f"{g}-predictions.csv",[dict(id=r["id"],day=r["day"],error=y[i],
                **{m:x[i] for m,x in methods.items()}) for i,r in enumerate(rows)])
        for m,x in methods.items():
            stats = metrics(y,x)
            summary.append(dict(launch=g,method=m,gap=abs(stats["coverage"]-.9),**stats))
            for day in np.unique(days):
                mask = days==day
                windows.append(dict(launch=g,method=m,day=day,**metrics(y[mask],x[mask])))
    save_csv(DEST/"summary.csv",summary)
    save_csv(DEST/"windows.csv",windows)
    save_csv(DEST/"macro.csv",[dict(method=m,**{k:np.mean([r[k] for r in summary if r["method"]==m])
        for k in ("gap","coverage","loss","median_km","mean_excess")}) for m in methods])
    seal(DEST/"complete.json",{p.as_posix():digest(p) for p in [DEST/"freeze.json",*DEST.glob("*.csv")]})


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with threadpool_limits(limits=1):
        {"rehearse":rehearse,"run":run}[sys.argv[1]]()
