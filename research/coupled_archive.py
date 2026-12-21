"""Verify EDC monthly file sizes and collect CHAMP's 2010 catalogue history."""
from pathlib import Path
import json,zipfile,hashlib
from sgp4.io import verify_checksum
from research.coupled_ode import ROOT


def main():
    root=Path("data/raw/champ")
    index={row.split()[-1]:int(row.split()[4]) for row in (root/"index.txt").read_text().splitlines() if row.strip()}
    files=[root/f"champ.20100{i}" for i in range(1,10)]
    for file in files:
        if file.stat().st_size!=index[file.name]:
            raise ValueError(file)
    pairs=[]
    with zipfile.ZipFile("data/raw/space-track/tle2010.txt.zip") as z,z.open(z.namelist()[0]) as f:
        for line in f:
            if line.startswith(b"1 26405"):
                pair=[line[:69].decode(),next(f)[:69].decode()]
                try:
                    verify_checksum(*pair)
                except ValueError:
                    continue
                if pair[1].startswith("2 26405"):
                    pairs.append(pair)
    ROOT.mkdir(exist_ok=True)
    path=ROOT/"champ.json"
    if path.exists() and json.loads(path.read_text())!=pairs:
        raise ValueError("CHAMP archive changed")
    path.write_text(json.dumps(pairs))
    files.append(path)
    (ROOT/"champ-sources.json").write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2))
    print(len(pairs))


if __name__=="__main__":
    main()
