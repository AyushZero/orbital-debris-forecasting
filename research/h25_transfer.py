"""Locked H25 companion. Only read 2026 data after H24 transfer has succeeded."""
from unittest.mock import patch
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from research.h25_features import (ROOT,OLD,H23,Path,load,verify,digest,seal,save_csv,log,raw,
                              GROUPS,key,enrich,h12)
from research.h24_data import STARTS
from research.h25_report import bundle,score,report,tables_for_group,compare
from research.h25_pool import pooled,adjustment,SPLIT

DEST=ROOT/"transfer"
BASE=OLD/"transfer"


def main(action):
    DEST.mkdir(exist_ok=True)
    rehearsal=action=="rehearse"
    year=2025 if rehearsal else 2026
    paths=[Path(__file__),ROOT/"inputs.json",ROOT/"model.json",ROOT/"pool/inputs.json",
           ROOT/"pool/2025/complete.json",BASE/"inputs.json",Path(report.__file__),
           Path("research/h24_stats.py"),Path("research/h25_report.py")]
    for p in paths:
        if p.suffix==".json":
            verify(p)
    if rehearsal:
        expected={key(r):r for r in load(ROOT/"pool/2025/predictions.csv") if int(r["start"]) in STARTS[:4]}
    else:
        verify(DEST/"inputs.json")
        verify(BASE/"complete.json")
        expected={key(r):r for r in load(BASE/"predictions.csv")}
        paths.extend([DEST/"inputs.json",BASE/"complete.json",BASE/"2026/elements.csv"])
    tables=dict(predictions=[],windows=[],summary=[],availability=[],intervals=[],influence=[])
    for g in GROUPS:
        src=raw(year,g) if rehearsal else BASE
        p=(OLD if rehearsal else BASE)/str(year)/(g+".csv")
        verify(p.with_suffix(".json"))
        paths.extend([p,ROOT/"fit/2024"/SPLIT[g]/"complete.json",H23/"broad/external"/SPLIT[g]/"fit.json"])
        rows=[r for r in load(p) if int(r["start"]) in STARTS[:4]]
        with patch.object(h12,"OUT",src):
            enrich(rows,h12.tracks(year))
        out=score(rows,bundle(2024,g))
        out["pool_raw"]=pooled(out["h24"],out["phase"],out["joint"])
        out["pool_budget"]=adjustment(ROOT/"fit/2024"/SPLIT[g])*out["pool_raw"]
        batch=[]
        for i,r in enumerate(rows):
            ref=expected.pop(key(r))
            assert float(ref["error"])==float(r["error"])
            for name in (out if rehearsal else ["h24"]):
                np.testing.assert_allclose(out[name][i],float(ref[name if rehearsal else "scaled"]),rtol=1e-10)
            batch.append(dict(group=g,id=r["id"],day=r["day"],start=r["start"],error=r["error"],
                              **{k:v[i] for k,v in out.items()}))
        tables["predictions"].extend(batch)
        n=sum(m["group"]==g for m in load(src/"members.csv"))
        tables_for_group(tables,batch,dict(group=g,pool=SPLIT[g],fold=SPLIT[g]),n,tuple(out),False)
    assert not expected
    if rehearsal:
        seal(DEST/"inputs.json",{p.as_posix():digest(p) for p in paths})
        log(f"H25e Reproduced {len(tables['predictions'])} 2025 rows, all variants. 2026 companion sealed.")
        return
    report.aggregate(tables)
    for name in out:
        if name!="h24":
            compare("2026",tables["windows"],"h24",name,tables["intervals"],tables["influence"])
    for name,rows in tables.items():
        p=DEST/(name+".csv")
        save_csv(p,rows)
        paths.append(p)
    seal(DEST/"complete.json",{p.as_posix():digest(p) for p in paths})
    log("H25 2026 transfer saved. Review coverage, width, loss and availability together.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["rehearse"],["run"]):
        raise ValueError("Specify rehearse or run with assertions")
    with threadpool_limits(limits=1):
        main(sys.argv[1])
