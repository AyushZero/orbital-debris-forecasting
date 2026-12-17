"""Support the observed AppleDouble companion without altering the raw ZIP or H12."""
from zipfile import ZipFile
from unittest.mock import patch
from research.h24_archive import DEST,h12,main,Path,seal,digest


class Annual2023(ZipFile):
    def infolist(self):
        files=[f for f in super().infolist() if not f.is_dir()]
        names=sorted(f.filename for f in files)
        if names!=["__MACOSX/._tle2023.txt","tle2023.txt"]:
            raise ValueError(f"Unexpected 2023 archive members: {names}")
        return [f for f in files if f.filename=="tle2023.txt"]


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with patch.object(h12,"ZipFile",Annual2023):
        main(2023)
    seal(DEST/"zip.json",{p.as_posix():digest(p) for p in
          (Path(__file__),DEST/"2023/sources.json",DEST/"2023/extract.json")})

