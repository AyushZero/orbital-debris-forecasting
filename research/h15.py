"""Run the frozen H15 cohort through the existing H12 scoring pipeline."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
from unittest.mock import patch

from threadpoolctl import threadpool_limits

from research import h12, h13, h14
from research.h14 import PREVIOUS, USED, digest, load, log, read, save_csv, seal

ROOT = Path("results/h15-v1")
GROUPS = {
    "delta76": ("1976-077", "DELTA 1 DEB"),
    "delta78": ("1978-026", "DELTA 1 DEB"),
    "cosmos1823": ("1987-020", "COSMOS 1823 DEB"),
    "cz4_90": ("1990-081", "CZ-4 DEB"),
    "nimbus": ("1966-040", "NIMBUS 2 DEB"),
    "cosmos2499": ("2014-028", "COSMOS 2499 DEB"),
    "usa40": ("1989-061", "USA 40 R/B DEB"),
    "pslv": ("2001-049", "PSLV DEB"),
    "agena69": ("1969-082", "THORAD AGENA D DEB"),
    "cosmos839": ("1976-067", "COSMOS 839 DEB"),
    "cz3c": ("2010-057", "CZ-3C DEB"),
    "meteor": ("1979-095", "METEOR 2-5 DEB"),
}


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
             h13.ROOT / "members.csv", h14.ROOT / "members.csv", h12.OLD / "features.csv"]
    paths = prior + [Path(__file__), h12.RAW / "satcat.csv", Path("H15_PROTOCOL.md")] + [
        Path("research") / (name + ".py") for name in
        ("h12", "h13", "h14", "h14_geometry", "h13_geometry", "h14_followup", "h15_model", "calendar_data")]
    ROOT.mkdir(exist_ok=True)
    seal(ROOT / "protocol.json", {p.as_posix(): digest(p) for p in paths})
    used = USED | {key[0] for groups in (PREVIOUS, h12.GROUPS, h13.GROUPS, h14.GROUPS)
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
            log(f"H15b {year} extraction verified.")
    inventory = []
    with patch.object(h12, "OUT", ROOT):
        for year in h12.YEARS:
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
    log(f"H15b timing complete. Eligible groups {groups}.")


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
        from research.h15_model import verify_freeze
        verify_freeze()
    with threadpool_limits(limits=1), patch.object(h12, "OUT", ROOT), patch.object(
            h12, "log", lambda message: log(message.replace("H12", "H15"))):
        h12.forecast(int(action))


if __name__ == "__main__":
    main()
