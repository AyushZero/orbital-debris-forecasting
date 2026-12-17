"""Reconstruct all matched pair epochs from cached elements, replay and verify source exclusion."""
from unittest.mock import patch
from bisect import bisect_right
from research.h12_report import replay
from research.h23 import ROOT,source,read,load,verify,seal,save_csv,Path,h12,digest,log
from research.h22_model import TRAIN


def main():
    verify(ROOT/"inputs.json")
    verify(ROOT/"split.json")
    split=load(ROOT/"split.csv")
    dest=ROOT/"checks"
    dest.mkdir(exist_ok=True)
    paths=[Path(__file__),ROOT/"split.json"]
    allchecks=[]
    for pool in dict.fromkeys(s["pool"] for s in split):
        receipt=dest/(pool+".json")
        path=dest/(pool+".csv")
        paths.append(receipt)
        if receipt.exists():
            verify(receipt)
            allchecks.extend(load(path))
            continue
        src=source(pool)
        with patch.object(h12,"OUT",src):
            tracks=h12.tracks(2025)
        epochs={k:sorted(v) for k,v in tracks.items()}
        checks=[]
        inputs=[path,src/"2025/elements.csv"]
        for s in split:
            if s["pool"]!=pool:
                continue
            group=s["group"]
            folder=ROOT/s["fold"]
            verify(folder/"fit.json")
            info=read(folder/"calibration.json")
            assert group not in info["source"]
            assert set(info["source"])=={r["group"] for r in split if r["fold"] not in (s["fold"],"external")}
            ids={int(r["id"]) for r in load(src/"members.csv") if r["group"]==group}
            verify(ROOT/"data"/(group+".json"))
            data=ROOT/"data"/(group+".csv")
            inputs.extend([data,folder/"calibration.json"])
            rows=load(data)
            for r in rows:
                assert int(r["id"]) in ids and r["group"]==group
                t=epochs[r["id"]]
                cutoff=h12.utc(2025)+int(r["day"])*86400
                i=bisect_right(t,cutoff)-1
                origin=float(r["origin"])
                assert i>=2 and t[i]==origin and 0<=cutoff-origin<=3*86400
                assert abs((cutoff-origin)/86400-float(r["age"]))<1e-8
                assert t[i-2]>=origin-14*86400
                target=origin+30*86400
                j=bisect_right(t,target)
                r["epoch"]=min(t[j-1:j+1],key=lambda x:abs(x-target))
                r["sgp4"]=r["error"]
            checks.append(dict(pool=pool,group=group,**replay(2025,rows,tracks)))
        save_csv(path,checks)
        seal(receipt,{p.as_posix():digest(p) for p in inputs})
        log(f"H23 verification {pool} replayed {sum(r['pairs'] for r in checks)} pairs.")
        allchecks.extend(checks)
    seal(dest/"complete.json",{p.as_posix():digest(p) for p in paths})
    print(sum(int(r["pairs"]) for r in allchecks),max(float(r["max_error_difference_km"]) for r in allchecks))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
