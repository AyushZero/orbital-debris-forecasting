from research.transfer_inventory import ZipFile,RAW,Satrec,verify_checksum,ROOT,lock,sat_epoch_datetime
with ZipFile(RAW/"tle2021.txt.zip") as z,z.open("tle2021.txt") as f:
    rows={}
    for a in f:
        if a[:7]!=b"1 27386":
            continue
        b=next(f)
        if b[:7]!=b"2 27386" or not a[68:69].isdigit() or not b[68:69].isdigit():
            continue
        lines=[s[:69].decode() for s in (a,b)]
        verify_checksum(*lines)
        rows.setdefault(sat_epoch_datetime(Satrec.twoline2rv(*lines)).timestamp(),lines)
    print(len(rows))
    lock(ROOT/"envisat.json",list(rows.values()))
