from research.prop_arcs import ROOT,RAW,ZipFile,verify_checksum,Satrec,lock,read
from research.triad_prepare import observed
from research.energy_prepare import PRIOR


def collect():
    tracks=read(PRIOR/"ande.json")
    with ZipFile(RAW/"tle2010.txt.zip") as z,z.open(z.namelist()[0]) as f:
        for a in f:
            if a[:7] not in (b"1 35693",b"1 35694"):
                continue
            b=next(f)
            if b[:7]!=b"2 "+a[2:7] or not (a[68:69].isdigit() and b[68:69].isdigit()):
                continue
            try:
                pair=[t[:69].decode() for t in (a,b)]
                verify_checksum(*pair)
                observed(Satrec.twoline2rv(*pair))
                tracks[a[2:7].decode()].append(pair)
            except ValueError:
                continue
    lock(ROOT/"spheres.json",tracks)


if __name__=="__main__":
    collect()
