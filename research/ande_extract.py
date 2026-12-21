"""Matched catalogue histories for the two laser-tracked spheres."""
from research.cartesian_inventory import ZipFile,RAW,Satrec,verify_checksum,ROOT,lock,sat_epoch_datetime

if __name__=="__main__":
    with ZipFile(RAW/"tle2009.txt.zip") as z,z.open("tle2009.txt") as f:
        rows={"35693":{},"35694":{}}
        for a in f:
            if a[:7] not in (b"1 35693",b"1 35694"):
                continue
            b=next(f)
            if b[:7]!=b"2 "+a[2:7] or not a[68:69].isdigit() or not b[68:69].isdigit():
                continue
            lines=[s[:69].decode() for s in (a,b)]
            verify_checksum(*lines)
            rows[a[2:7].decode()].setdefault(sat_epoch_datetime(Satrec.twoline2rv(*lines)).timestamp(),lines)
        print([len(v) for v in rows.values()])
        lock(ROOT/"ande.json",{k:list(v.values()) for k,v in rows.items()})
