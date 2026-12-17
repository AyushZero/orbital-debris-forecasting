"""Run the frozen H16 cohort through the existing H12 scoring pipeline."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
from unittest.mock import patch

from threadpoolctl import threadpool_limits

from research import h12, h13, h14, h15, calendar_data
from research.h14 import PREVIOUS, USED, digest, load, log, read, save_csv, seal

ROOT = Path("results/h16-v1")
GROUPS = {
    "delta77": ("1977-065", "DELTA 1 DEB"),
    "cosmos1375": ("1982-055", "COSMOS 1375 DEB"),
    "dmsp11": ("1991-082", "DMSP 5D-2 F11 DEB"),
    "cosmos886": ("1976-126", "COSMOS 886 DEB"),
    "meteor8": ("1982-025", "METEOR 2-8 DEB"),
    "cosmos2491": ("2013-076", "COSMOS 2491 DEB"),
    "meteor17": ("1988-005", "METEOR 2-17 DEB"),
    "sl12": ("1989-039", "SL-12 DEB"),
    "cz3c12": ("2012-008", "CZ-3C DEB"),
    "delta72": ("1972-058", "DELTA 1 DEB"),
    "sl14_87": ("1987-068", "SL-14 DEB"),
    "sl14_91": ("1991-068", "SL-14 DEB"),
}
DATES = {2024: range(40,321,40), 2025: range(20,301,40)}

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
             h13.ROOT / "members.csv", h14.ROOT / "members.csv", h15.ROOT / "members.csv", h12.OLD / "features.csv"]
    paths = prior + [Path(__file__), h12.RAW / "satcat.csv", Path("H16_PROTOCOL.md")] + [
        Path("research") / (name + ".py") for name in
        ("h12", "h13", "h14", "h14_geometry", "h13_geometry", "h14_followup", "h15_model", "h15", "h16_model", "calendar_data")]
    ROOT.mkdir(exist_ok=True)
    seal(ROOT / "protocol.json", {p.as_posix(): digest(p) for p in paths})
    used = USED | {key[0] for groups in (PREVIOUS, h12.GROUPS, h13.GROUPS, h14.GROUPS, h15.GROUPS)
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
            log(f"H16b {year} extraction verified.")
    inventory = []
    with patch.object(h12, "OUT", ROOT):
        for year in h12.YEARS:
            with patch.object(h12, "DAYS", DATES[year]):
                timing = h12.timing(year, members, h12.tracks(year))
            save_csv(ROOT / str(year) / "timing.csv", timing)
            for group in GROUPS:
                rows = [row for row in timing if row["group"] == group]
                paired = [row for row in rows if row["status"] == "matched"]
                days = Counter(row["day"] for row in paired)
                inventory.append(dict(year=year, group=group, ids=len({row["id"] for row in paired}),
                                      windows=sum(n >= 10 for n in days.values()),
                                      **Counter(row["status"] for row in rows)))
    path = ROOT / "inventory.csv"
    save_csv(path, inventory)
    groups = [g for g in GROUPS if all(row["ids"] >= 30 and row["windows"] >= 4
                                      for row in inventory if row["group"] == g)]
    seal(ROOT / "selected.json", dict(groups=groups, inventory=digest(path)))
    log(f"H16b timing complete. Eligible groups {groups}.")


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
        from research.h16_model import verify_freeze
        verify_freeze()
    with threadpool_limits(limits=1), patch.object(h12, "OUT", ROOT), patch.object(
            h12, "log", lambda message: log(message.replace("H12", "H16"))):
        with patch.object(calendar_data, "DAYS", DATES[int(action)]):
            h12.forecast(int(action))


if __name__ == "__main__":
    main()

