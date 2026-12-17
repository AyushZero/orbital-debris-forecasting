"""Stream cached GP CSV rows through SQLite, convert selected tracks in bounded batches."""
import csv
import json
import sqlite3
from collections import Counter
from datetime import datetime, timezone
from itertools import groupby
from pathlib import Path
import numpy as np
from astropy import units as u
from astropy.coordinates import TEME, GCRS, CartesianRepresentation, CartesianDifferential
from astropy.time import Time
from astropy.utils import iers
from sgp4.api import Satrec
from sgp4 import omm

iers.conf.auto_download = False
DAY = 86400
DATES = dict(fengyun="2007-01-11", iridium="2009-02-10",
             cosmos2251="2009-02-10", cosmos1408="2021-11-15")
RAW = Path("data/raw")
CLEAN = Path("data/clean")


def utc(s):
    d = datetime.fromisoformat(s)
    return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).timestamp()


def weather(path, fills=None):
    days = {}
    last_observed = None
    for line in path.read_text().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        x = line.split()
        if len(x) != 28:
            raise ValueError(f"Check GFZ layout: {line}")
        day = int(datetime(*map(int, x[:3]), tzinfo=timezone.utc).timestamp()/DAY)
        kp = list(map(float, x[7:15]))
        flux, ap = float(x[25]), float(x[23])
        if int(x[27]) < 1 or not np.isfinite([flux, ap, *kp]).all():
            continue
        if flux > 0:
            last_observed = day, flux
        if ap < 0 or min(kp) < 0:
            continue
        if flux == -1 and last_observed is not None and 0 < day-last_observed[0] <= 2:
            flux = last_observed[1]
            if fills is not None:
                fills[day] = last_observed[0]
        if flux > 0:
            days[day] = [flux, ap, *kp]
    if not days or not np.isfinite(list(days.values())).all():
        raise ValueError("No valid definitive weather or nonfinite values")
    return days


def state(row):
    t = utc(row["EPOCH"])
    if not row.get("MEAN_MOTION") and row.get("TLE_LINE1") and row.get("TLE_LINE2"):
        from sgp4.conveniences import sat_epoch_datetime
        sat = Satrec.twoline2rv(row["TLE_LINE1"], row["TLE_LINE2"])
        if sat.satnum != int(row["NORAD_CAT_ID"]) or abs(sat_epoch_datetime(sat).timestamp()-t) > .001:
            raise ValueError(f"TLE disagrees with row catalogue ID or epoch: {row['NORAD_CAT_ID']}")
    else:
        sat = Satrec()
        fields = dict(row, EPOCH=datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f"))
        omm.initialize(sat, fields)
    code, r, v = sat.sgp4(sat.jdsatepoch, sat.jdsatepochF)
    if code or not np.isfinite([*r, *v, sat.bstar]).all():
        return None
    return (t, *r, *v, sat.bstar)


def transform(rows):
    x = np.asarray(rows, dtype=float)
    t = Time(x[:, 0], format="unix", scale="utc")
    rep = CartesianRepresentation(x[:, 1:4].T*u.km,
            differentials=CartesianDifferential(x[:, 4:7].T*u.km/u.s))
    out = TEME(rep, obstime=t).transform_to(GCRS(obstime=t))
    x[:, 1:4] = out.cartesian.xyz.to_value(u.m).T
    x[:, 4:7] = out.velocity.d_xyz.to_value(u.m/u.s).T
    return x


def atomic(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, allow_nan=False))
    tmp.replace(path)


def write_tracks(db, members, clean, max_rows=16384, convert=transform):
    """Transform bounded batches and split results back into individual tracks."""
    index = {}
    batch = []
    row_count = 0

    def flush():
        states = convert([row for _, track in batch for row in track])
        offset = 0
        for key, track in batch:
            end = offset+len(track)
            np.save(clean/f"{key}.npy",states[offset:end])
            index[key] = members[key]
            offset = end
        batch.clear()

    cursor = db.execute("SELECT id,t,r,s,z,u,v,w,b FROM gp ORDER BY id,t")
    for key, source in groupby(cursor, key=lambda row:row[0]):
        track = [row[1:] for row in source]
        if batch and row_count+len(track) > max_rows:
            flush()
            row_count = 0
        batch.append((key,track))
        row_count += len(track)
    if batch:
        flush()
    return index


def prepare(raw=RAW, clean=CLEAN, *, frame_grid=False):
    clean.mkdir(parents=True, exist_ok=True)
    fills = {}
    atomic(clean/"weather.json", weather(raw/"gfz.txt", fills))
    atomic(clean/"weather-fills.json", fills)
    members = {}
    with (raw/"members.csv").open(encoding="utf-8-sig") as stream:
        for row in csv.DictReader(stream):
            key, cloud = row["NORAD_CAT_ID"], row["cloud"]
            if not key.isdigit() or key in members or cloud not in DATES:
                raise ValueError(row)
            members[key] = cloud
    files = sorted(raw.glob("gp*.csv"))
    if not members or not files:
        raise ValueError("Need members.csv and gp*.csv")
    counts = Counter()
    db = sqlite3.connect(clean/"staging.sqlite")
    db.execute("CREATE TABLE IF NOT EXISTS gp (id,t,r,s,z,u,v,w,b, PRIMARY KEY(id,t))")
    db.execute("DELETE FROM gp")
    for path in files:
        with path.open(encoding="utf-8-sig") as stream:
            for row in csv.DictReader(stream):
                key = row["NORAD_CAT_ID"]
                if key not in members or row["OBJECT_TYPE"] != "DEBRIS":
                    counts["excluded"] += 1
                    continue
                t = utc(row["EPOCH"])
                if not 0 <= t-utc(DATES[members[key]]) <= 426*DAY or (
                        row.get("DECAY_DATE") and t >= utc(row["DECAY_DATE"])+DAY):
                    counts["outside"] += 1
                    continue
                item = state(row)
                if item is None:
                    counts["sgp4_error"] += 1
                    continue
                added = db.execute("INSERT OR IGNORE INTO gp VALUES (?,?,?,?,?,?,?,?,?)",
                                   (key, *item)).rowcount
                counts["kept" if added else "duplicate"] += 1
        db.commit()
    convert = transform
    if frame_grid:
        from .frame_grid import FrameGrid
        convert = FrameGrid()
    index = write_tracks(db, members, clean, convert=convert)
    counts["empty_tracks"] = len(members)-len(index)
    db.close()
    if not index:
        raise ValueError(f"No usable tracks: {counts}")
    atomic(clean/"index.json", index)
    atomic(clean/"counts.json", counts)
    print(counts)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frame-grid", action="store_true",
                        help="Interpolate Astropy frame rotations on a 30-minute grid")
    prepare(frame_grid=parser.parse_args().frame_grid)
