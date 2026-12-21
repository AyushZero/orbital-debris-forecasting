"""Inventory only. Atmospheric reentry observations must stay outside orbital folds."""
import io
import tarfile
import hashlib
from pathlib import Path
import h5py
import numpy as np


def inventory(path):
    if hashlib.md5(path.read_bytes()).hexdigest()!="cf27057b2b6a8b21e6f6fce457c9d454":
        raise ValueError("Unexpected Zenodo 20070800 archive")
    points=[]
    with tarfile.open(path,"r|gz") as archive:
        for item in archive:
            if not item.name.startswith("zenodo/fragments/triangulated_positions/") or "/._" in item.name or not item.name.endswith(".h5"):
                continue
            with h5py.File(io.BytesIO(archive.extractfile(item).read()),"r") as f:
                points.append([f["time"][()],f["geoloc"][2]/1000])
    return np.asarray(points)


if __name__=="__main__":
    p=inventory(Path("data/raw/zenodo_part01_core_metadata.tar.gz"))
    print(len(p),"points, elapsed seconds",np.ptp(p[:,0]),"height km",p[:,1].min(),p[:,1].max())
