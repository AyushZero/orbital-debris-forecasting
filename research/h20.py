"""Run the frozen H20 cohort through the existing H12 scoring pipeline."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
from unittest.mock import patch

from threadpoolctl import threadpool_limits

from research import h12, h13, h14, h15, h16, calendar_data
from research.h14 import PREVIOUS, USED, digest, load, log, read, save_csv, seal

ROOT = Path("results/h20-v1")
GROUPS = {
    "cz3b11": ("2011-077", "CZ-3B DEB"),
    "cz3a07": ("2007-003", "CZ-3A DEB"),
    "intelsat": ("2016-053", "INTELSAT 33E DEB"),
    "titan68": ("1968-081", "TITAN 3C TRANSTAGE DEB"),
    "h2a": ("2012-025", "H-2A DEB"),
    "titan65": ("1965-082", "TITAN 3C TRANSTAGE DEB"),
    "sl12_10": ("2010-041", "SL-12 DEB"),
    "cosmos397": ("1971-015", "COSMOS 397 DEB"),
    "delta4": ("2007-054", "DELTA 4H DEB"),
    "cz3b10": ("2010-042", "CZ-3B DEB"),
    "delta75": ("1975-004", "DELTA 1 DEB"),
    "sl14_78": ("1978-100", "SL-14 DEB"),
    "cosmos249": ("1968-091", "COSMOS 249 DEB"),
    "sl12_07": ("2010-007", "SL-12 DEB"),
    "cosmos252": ("1968-097", "COSMOS 252 DEB"),
    "ariane86": ("1986-019", "ARIANE 1 DEB"),
    "scout": ("1965-063", "SCOUT B DEB"),
    "ops856": ("1966-077", "OPS 0856 DEB"),
    "ariane79": ("1979-104", "ARIANE 1 DEB"),
    "meteor11": ("1984-072", "METEOR 2-11 DEB"),
    "usa32": ("1988-078", "USA 32 DEB"),
}
DATES = {2024: range(40,321,40), 2025: range(20,321,20)}
SCHEDULES = {20: range(20,301,40), 40: range(40,321,40)}

def extract(year):
    with patch.object(h12, "OUT", ROOT):
        h12.extract(year)
    return year


def verify(receipt):
    for path, expected in read(receipt).items():
        if digest(Path(path)) != expected:
            raise ValueError(f"Changed input: {path}")


def prepare():
    prior = [Path("results/confirm-v1/members.csv"), h12.OUT / "members.csv",
             h13.ROOT / "members.csv", h14.ROOT / "members.csv", h15.ROOT / "members.csv", h16.ROOT / "members.csv", h12.OLD / "features.csv"]
    paths = prior + [Path(__file__), h12.RAW / "satcat.csv", Path("H20_PROTOCOL.md")] + [
        Path("research") / (name + ".py") for name in
        ("h12", "h13", "h14", "h14_geometry", "h13_geometry", "h14_followup", "h15_model", "h15", "h16_model", "h16", "h18", "h19_guard", "calendar_data")]
    ROOT.mkdir(exist_ok=True)
    seal(ROOT / "protocol.json", {p.as_posix(): digest(p) for p in paths})
    used = USED | {key[0] for groups in (PREVIOUS, h12.GROUPS, h13.GROUPS, h14.GROUPS, h15.GROUPS, h16.GROUPS)
                  for key in groups.values()}
    assert not used.intersection(key[0] for key in GROUPS.values())
    with patch.object(h12, "GROUPS", GROUPS):
        members = h12.membership()
    for row in members:
        row["id"] = row["id"].zfill(5)
    ids = {row["id"] for row in members}
    assert len(ids) == len(members)
    for path in prior:
        assert ids.isdisjoint(row["id"].zfill(5) for row in load(path))
    save_csv(ROOT / "members.csv", members)

    with ProcessPoolExecutor(max_workers=2) as pool:
        for year in pool.map(extract, h12.YEARS):
            log(f"H20b {year} extraction verified.")
    inventory = []
    with patch.object(h12, "OUT", ROOT):
        for year in h12.YEARS:
            with patch.object(h12, "DAYS", DATES[year]):
                timing = h12.timing(year, members, h12.tracks(year))
            save_csv(ROOT / str(year) / "timing.csv", timing)
            for start in ([40] if year==2024 else SCHEDULES):
                for group in GROUPS:
                    rows = [r for r in timing if r["group"]==group and r["day"] in SCHEDULES[start]]
                    paired = [r for r in rows if r["status"]=="matched"]
                    days = Counter(r["day"] for r in paired)
                    inventory.append(dict(year=year, start=start, group=group,
                                          ids=len({r["id"] for r in paired}),
                                          windows=sum(n>=10 for n in days.values()),
                                          **Counter(row["status"] for row in rows)))
    path = ROOT / "inventory.csv"
    save_csv(path, inventory)
    groups = [g for g in GROUPS if all(row["ids"] >= 20 and row["windows"] >= 4
                                      for row in inventory if row["group"] == g)]
    seal(ROOT / "selected.json", dict(groups=groups, inventory=digest(path)))
    log(f"H20b timing complete. Eligible groups {groups}.")


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    action, = sys.argv[1:]
    if action == "prepare":
        prepare()
        return
    if action not in ("2024", "2025"):
        raise ValueError(action)
    verify(ROOT / "protocol.json")
    if action == "2025":
        from research.h20_report import verify_freeze
        verify_freeze()
    with threadpool_limits(limits=1), patch.object(h12, "OUT", ROOT), patch.object(
            h12, "log", lambda message: log(message.replace("H12", "H20"))):
        with patch.object(calendar_data, "DAYS", DATES[int(action)]):
            h12.forecast(int(action))


if __name__ == "__main__":
    main()


