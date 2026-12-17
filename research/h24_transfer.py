"""Later-year confirmation on six eccentric launches, independent of the H16 ID list."""
from unittest.mock import patch
import sys
from zipfile import ZipFile
import numpy as np
from threadpoolctl import threadpool_limits
from research import h23_report as report
from research.h24_archive import rows_for,DEST as ARCHIVE
from research.h24_report import evaluate,joblib
from research.h24_model import ROOT,OLD,Path,read,load,seal,save_csv,source,digest,verify,h12,GROUPS,log
from research.h24_data import STARTS
from research.h23_model import radius,design
from research.h24_stats import compare
from research.h22_audit import key
from research.h12_report import replay

DEST=ROOT/"transfer"


class Annual2026(ZipFile):
    def infolist(self):
        files=[f for f in super().infolist() if not f.is_dir()]
        data=[f for f in files if f.filename!="__MACOSX/._tle2026.txt"]
        if len(data)!=1 or not data[0].filename.lower().endswith(".txt"):
            raise ValueError("Inspect 2026 archive members before proceeding")
        return data


def main(action):
    DEST.mkdir(exist_ok=True)
    rehearsal=action=="rehearse"
    year=2025 if rehearsal else 2026
    verify(ROOT/"inputs.json")
    verify(ROOT/"scores/complete.json")
    members=load(ARCHIVE/"members.csv")
    split={s["group"]:s for s in load(OLD/"split.csv") if s["group"] in GROUPS}
    paths=[Path(__file__),ROOT/"inputs.json",ROOT/"scores/complete.json",ARCHIVE/"inputs.json",
           Path("research/h24_report.py"),Path("research/h24_stats.py"),Path("research/h24_archive.py"),
           Path("research/h23_model.py"),Path(report.__file__)]
    if rehearsal:
        archive_ids={r["id"] for r in members}
        assert len(archive_ids)==len(members)==696
        save_csv(DEST/"members.csv",members)
        (DEST/"norad-ids.txt").write_text(",".join(str(int(x)) for x in sorted(archive_ids))+"\n")
        paths.extend([DEST/"members.csv",DEST/"norad-ids.txt"])
        expected={key(r):r for r in load(ROOT/"scores/predictions.csv") if int(r["start"]) in STARTS[:4]}
    else:
        verify(DEST/"inputs.json")
        if (DEST/"complete.json").exists():
            verify(DEST/"complete.json")
            return
        members=load(DEST/"members.csv")
        with patch.object(h12,"OUT",DEST),patch.object(h12,"ZipFile",Annual2026):
            h12.extract(year)
        paths.extend([DEST/"inputs.json",DEST/"2026/elements.csv",DEST/"2026/sources.json"])
    tables=dict(predictions=[],availability=[],summary=[],windows=[],replay=[],intervals=[],influence=[])
    for pool in ("H12","H13","H14","H15"):
        with patch.object(h12,"OUT",source(pool) if rehearsal else DEST):
            tracks=h12.tracks(year)
        spec=ROOT/pool
        broad=OLD/"broad/external"/pool
        for p in (spec/"fit.json",broad/"fit.json"):
            verify(p)
            paths.append(p)
        models=joblib.load(spec/"trees.joblib")
        baseline=joblib.load(broad/"model.joblib")
        for g in GROUPS:
            if split[g]["pool"]!=pool:
                continue
            ids=[r["id"] for r in members if r["group"]==g]
            p=DEST/str(year)/(g+".csv")
            if not rehearsal and p.with_suffix(".json").exists():
                verify(p.with_suffix(".json"))
                rows=load(p)
            else:
                rows=[r for k in ids for r in rows_for(tracks[k],g,k,year)]
                if not rows:
                    raise ValueError(f"No usable {g} rows. Check that all six launch groups are supplied.")
                if not rehearsal:
                    save_csv(p,rows)
                    seal(p.with_suffix(".json"),{p.as_posix():digest(p)})
            tables["replay"].append(dict(group=g,**replay(year,[dict(r,sgp4=r["error"]) for r in rows],tracks)))
            out=evaluate(rows,read(spec/"train.json"),models)
            out["broad"]=radius(baseline,design(rows,"full"))
            batch=[]
            for i,r in enumerate(rows):
                record=dict(group=g,id=r["id"],day=r["day"],start=r["start"],error=r["error"],
                            **{k:v[i] for k,v in out.items()})
                if rehearsal:
                    ref=expected.pop(key(r))
                    np.testing.assert_allclose([float(ref[k]) for k in ("error",*out)],
                        [float(record[k]) for k in ("error",*out)],rtol=1e-11,atol=1e-8)
                batch.append(record)
            tables["predictions"].extend(batch)
            with patch.object(report,"STARTS",STARTS[:4]):
                report.score(batch,dict(group=g,pool=pool,fold=pool),tuple(out),tables,len(ids))
    if rehearsal:
        assert not expected
        seal(DEST/"inputs.json",{p.as_posix():digest(p) for p in paths})
        log(f"H24f 2026 companion replayed {len(tables['predictions'])} 2025 predictions. 696-ID list saved.")
        return
    for name in ("availability","predictions","replay"):
        save_csv(DEST/(name+".csv"),tables[name])
    if any(r["matched"]==0 for r in tables["availability"]):
        raise ValueError("Incomplete 2026 windows. Inspect availability before paired resampling.")
    report.aggregate(tables)
    compare("2026",tables["windows"],"broad","scaled",tables["intervals"],tables["influence"])
    for name,rows in tables.items():
        p=DEST/(name+".csv")
        save_csv(p,rows)
        paths.append(p)
    seal(DEST/"complete.json",{p.as_posix():digest(p) for p in paths})
    log("H24 2026 companion scored. Inspect availability before interpreting.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["rehearse"],["run"]):
        raise ValueError("Specify rehearse or run with assertions")
    with threadpool_limits(limits=1):
        main(sys.argv[1])
