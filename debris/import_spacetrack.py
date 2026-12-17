"""Import a local SATCAT snapshot and six Space-Track yearly TLE archives."""
import argparse
import csv
import hashlib
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import re
from zipfile import ZipFile

from sgp4.api import Satrec
from sgp4.conveniences import sat_epoch_datetime
from sgp4.alpha5 import from_alpha5

from .prepare import RAW, DATES, DAY, atomic, prepare, utc

LAUNCHES = {
    "1999-025": ("fengyun", {"FENGYUN1CDEB", "FY1CDEB"}),
    "1997-051": ("iridium", {"IRIDIUM33DEB"}),
    "1993-036": ("cosmos2251", {"COSMOS2251DEB"}),
    "1982-092": ("cosmos1408", {"COSMOS1408DEB"}),
}
YEARS = (2007, 2008, 2009, 2010, 2021, 2022)
FIELDS = ("NORAD_CAT_ID", "OBJECT_TYPE", "EPOCH", "DECAY_DATE", "TLE_LINE1", "TLE_LINE2")


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def catalog(path):
    members, review = {}, []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        required = {"OBJECT_TYPE", "NORAD_CAT_ID"}
        if not required.issubset(reader.fieldnames or ()) or not (
            {"OBJECT_ID","INTLDES"} & set(reader.fieldnames) and
            {"OBJECT_NAME","SATNAME"} & set(reader.fieldnames)
        ):
            raise ValueError("Expected Space-Track SATCAT CSV")
        for row in reader:
            if row["OBJECT_TYPE"] != "DEBRIS":
                continue
            designator = (row.get("OBJECT_ID") or row.get("INTLDES") or "").strip().upper()
            if re.match(r"^[0-9]{5}[A-Z]", designator):
                designator = ("19" if int(designator[:2]) >= 57 else "20")+designator[:2]+"-"+designator[2:]
            launch = LAUNCHES.get(designator[:8])
            name = (row.get("OBJECT_NAME") or row.get("SATNAME") or "").strip().upper()
            normalized = re.sub(r"[^A-Z0-9]", "", name)
            cloud_by_name = next((cloud for cloud,names in LAUNCHES.values() if normalized in names), None)
            if launch is None and cloud_by_name is None:
                continue
            key = row["NORAD_CAT_ID"].strip()
            if launch is None or launch[0] != cloud_by_name:
                review.append(dict(id=key, name=name, designator=designator))
                continue
            decay = (row.get("DECAY") or row.get("DECAY_DATE") or "").strip()
            if decay.lower() in ("null","null-val","none","0000-00-00"):
                decay = ""
            value = (cloud_by_name,decay)
            if not key.isdigit() or (key in members and members[key] != value):
                raise ValueError(f"Conflicting SATCAT object {key}")
            members[key] = value
    return members, review


def select(lines, members, counts):
    prior = None
    starts = {k:utc(v) for k,v in DATES.items()}
    for raw in lines:
        line = raw.decode("ascii",errors="replace").rstrip()
        if line.startswith("1 "):
            prior = line
            continue
        if not line.startswith("2 "):
            prior = None
            continue
        if prior is None or prior[2:7] != line[2:7]:
            counts["unpaired"] += 1
            prior = None
            continue
        first, prior = prior, None
        key = str(from_alpha5(first[2:7]))
        if key not in members:
            continue
        counts["matched_pairs"] += 1
        if len(first)<69 or len(line)<69:
            counts["short_tle"] += 1
            continue
        epoch = sat_epoch_datetime(Satrec.twoline2rv(first,line))
        cloud, decay = members[key]
        if not 0 <= epoch.timestamp()-starts[cloud] <= 426*DAY:
            counts["outside_window"] += 1
            continue
        counts["written"] += 1
        yield (key, "DEBRIS", epoch.isoformat(), decay, first, line)


def import_archives(source, raw=RAW):
    snapshot = source/"satcat.csv"
    archives = {}
    for year in YEARS:
        candidates = [source/f"{year}.zip", source/f"tle{year}.txt.zip"]
        found = [path for path in candidates if path.is_file()]
        if len(found) > 1:
            raise ValueError(f"Two archives for {year}: {found}")
        archives[year] = found[0] if found else candidates[0]
    missing = [p.name for p in (snapshot,*archives.values()) if not p.is_file()]
    if missing:
        raise FileNotFoundError(f"Place these exports in {source}: {', '.join(missing)}")
    members, review = catalog(snapshot)
    raw.mkdir(parents=True, exist_ok=True)
    atomic(raw/"satcat-review.json", review)
    distribution = Counter(cloud for cloud,_ in members.values())
    if set(distribution) != set(DATES):
        raise ValueError(f"Missing catalogues. Counts: {distribution}. See satcat-review.json")
    snapshot_hash = sha256(snapshot)
    code_hash = sha256(Path(__file__))
    output = raw/"members.csv"
    staged = output.with_suffix(".part")
    with staged.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("NORAD_CAT_ID","cloud"))
        writer.writerows((key,cloud) for key,(cloud,_) in sorted(members.items()))
    staged.replace(output)
    for year, archive in archives.items():
        out = raw/f"gp-annual-{year}.csv"
        receipt = raw/f"annual-{year}.json"
        signature = dict(archive=sha256(archive),satcat=snapshot_hash,importer=code_hash)
        if out.exists() and receipt.exists():
            print(year,"checking existing output",flush=True)
            import json
            existing = json.loads(receipt.read_text())
            if existing["inputs"] == signature and existing["csv_sha256"] == sha256(out):
                continue
            raise ValueError(f"Existing {out} was produced with different inputs. Preserve it before rerunning.")
        counts = Counter()
        staged = out.with_suffix(".part")
        with ZipFile(archive) as bundle, staged.open("w",newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(FIELDS)
            for entry in bundle.infolist():
                if entry.is_dir() or Path(entry.filename).suffix.lower() not in ("", ".txt",".tle",".2le",".3le"):
                    continue
                with bundle.open(entry) as lines:
                    writer.writerows(select(lines,members,counts))
        if not counts["written"]:
            raise ValueError(f"No in-window TLEs in {archive}; check its contents and SATCAT.")
        staged.replace(out)
        atomic(receipt,dict(inputs=signature,csv_sha256=sha256(out),counts=counts))
        print(year,dict(counts),flush=True)
    atomic(raw/"spacetrack-import.json",dict(satcat_sha256=snapshot_hash,members=distribution,
        ambiguous=len(review), processed_utc=datetime.now(timezone.utc).isoformat()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=RAW/"space-track")
    args = parser.parse_args()
    import_archives(args.source)
    prepare()
    from .audit import audit
    print(audit())


if __name__ == "__main__":
    main()
