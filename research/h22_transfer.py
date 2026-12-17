"""Frozen H22 2026 primary companion plus weather-free staggered direct comparison."""
from unittest.mock import patch
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from research import h17_transfer,h19_transfer,h21_transfer,h21_report,h22_report
from research.h22_direct import extended_fit,direct,DEST as DIRECT
from research.h22_model import ROOT,TRAIN,MODES,Path,read,load,digest,verify,seal,col,h12
from research.h22_history import DAY,Satrec,predict,nearest,history,extract,log
from research.h22_audit import key

DEST=ROOT/"transfer-v2"
STARTS=(37,42)


def timed(track,g,k,start,year):
    """Match the historical timing contract. Keep label construction out of design()."""
    times=np.array(sorted(track))
    sats=[Satrec.twoline2rv(*track[t][:2]) for t in times]
    valid=[]
    for d in range(start,start+320,40):
        cutoff=h12.utc(year)+d*DAY
        i=np.searchsorted(times,cutoff,side="right")-1
        if i<2 or times[i]<cutoff-3*DAY or times[i-2]<times[i]-14*DAY:
            continue
        t=times[i]
        j=nearest(times,t+30*DAY,DAY)
        if j is None:
            continue
        s=sats[i]
        base,truth=predict(s,sats[j]),predict(sats[j],sats[j])
        if base is None or truth is None or predict(s,s) is None:
            continue
        prev=nearest(times[:i],t-30*DAY,3*DAY)
        hind=predict(sats[prev],s) if prev is not None else None
        b=np.array([v.bstar for v in sats[np.searchsorted(times,t-14*DAY):i+1]])
        valid.append(dict(event=g,id=k,day=d,origin=t,age=(cutoff-t)/DAY,
            ecc=s.ecco,altitude=s.a*s.radiusearthkm-s.radiusearthkm,inclination=s.inclo,
            perigee=(s.a*(1-s.ecco)-1)*s.radiusearthkm,bstar=s.bstar,median_b=np.median(b),
            mad_b=np.median(abs(b-np.median(b))),drift_b=np.median(b[len(b)//2:])-np.median(b[:len(b)//2]),
            has_hind=int(hind is not None),hind_error=0 if hind is None else np.linalg.norm(
                hind[:3]-predict(s,s)[:3]),error=np.linalg.norm(base[:3]-truth[:3])))
    return [{**r,**h} for r,h in zip(valid,history(track,valid),strict=True)]


def supplemental(src,year,models,latest,tables):
    with patch.object(h12,"OUT",src):
        tracks=h12.tracks(year)
    members=load(src/"members.csv")
    groups=read(src/"selected.json")["groups"]
    assert len(groups)==9
    for s in STARTS:
        for g in groups:
            ids=[r["id"] for r in members if r["group"]==g]
            rows=[r for k in ids for r in timed(tracks[k],g,k,s,year)]
            if not rows:
                raise ValueError(f"No matched observations for {g} start {s}")
            assert min(col(rows,"origin"))>latest+5*DAY
            for d in range(s,s+320,40):
                tables["availability"].append(dict(group=g,start=s,day=d,members=len(ids),
                    matched=sum(r["day"]==d for r in rows)))
            def standalone(batch,yr,w):
                # Only use methods independent of the fixed and bounded inputs.
                unit=np.ones(len(batch))
                vals=direct(batch,models,unit,unit)
                del vals["floor95"]
                return vals,{r["day"]:{} for r in batch}
            with patch.object(h21_report,"radii",standalone),patch.object(h21_report,"SCOPES",h22_report.SCOPES):
                h21_report.evaluate(rows,year,None,dict(cohort="supplement",group=g,start=s),tables)


def primary_batch(rows,tracks,pred,models,latest,year,weather,meta,tables):
    obs={(r["event"],r["id"],int(r["day"])):r for r in rows}
    hist={key(r):dict(r,origin=str(r["origin"])) for r in extract(rows,tracks)}
    assert set(map(key,pred))==set(obs) and len(pred)==len(rows)
    batch=h22_report.joined(pred,hist,obs)
    h22_report.evaluate(batch,year,weather,{k:models[k] for k in MODES},latest,meta,tables)


def main(action):
    DEST.mkdir(exist_ok=True)
    manifest=DEST/"inputs.json"
    if action!="rehearse":
        verify(manifest)
        for src in (h17_transfer.DEST,h19_transfer.DEST,h21_transfer.DEST):
            verify(src/"complete.json")
    verify(ROOT/"inputs.json")
    verify(DIRECT/"inputs.json")
    models,latest=extended_fit()
    tables=dict(predictions=[],summary=[],windows=[],availability=[])
    if action=="rehearse":
        paths=[Path(__file__),ROOT/"inputs.json",DIRECT/"inputs.json",h21_transfer.DEST/"inputs.json",
               Path(h21_report.__file__),Path(h22_report.__file__),Path("research/h22_direct.py"),
               *TRAIN.glob("*.json"),h12.CLEAN/"weather.json"]
        for dest in (ROOT,DIRECT):
            for part in ("scores-development","scores-shifted"):
                p=dest/part/"complete.json"
                verify(p)
                paths.append(p)
        src=h17_transfer.OLD
        supplemental(src,2025,models,latest,tables)
        expected={key(r):r for r in load(DIRECT/"scores-development/predictions.csv")
                  if int(r["start"]) in STARTS and r["cohort"]=="H16"}
        for r in tables["predictions"]:
            ref=expected.pop(key(r))
            for m in ("error",*MODES,"reinforced","sparse"):
                np.testing.assert_allclose(r[m],float(ref[m]),rtol=1e-10,atol=1e-8)
        assert not expected
        original=ROOT/"shifted/H16"
        verify(original/"complete.json")
        paths.append(original/"complete.json")
        pred=load(original/"24/predictions.csv")
        check=dict(predictions=[],summary=[],windows=[])
        with patch.object(h12,"OUT",src):
            tracks=h12.tracks(2025)
        weather=read(h12.CLEAN/"weather.json")
        for g in read(src/"selected.json")["groups"]:
            rows=[r for r in load(original/"2025"/(g+".csv"))
                  if r["status"]=="ok" and int(r["day"]) in range(24,305,40)]
            primary_batch(rows,tracks,[r for r in pred if r["group"]==g],models,latest,
                          2025,weather,dict(cohort="H16",group=g,start=24),check)
        expected={key(r):r for r in load(ROOT/"scores-shifted/predictions.csv")
                  if r["start"]=="24" and r["cohort"]=="H16"}
        for r in check["predictions"]:
            ref=expected.pop(key(r))
            for m in ("bounded","guard","learned","shock","blend22"):
                np.testing.assert_allclose(r[m],float(ref[m]),rtol=1e-12)
        assert not expected
        log(f"H22e Primary transfer replayed {len(check['predictions'])} joins and forecasts.")
        paths.extend([src/"members.csv",src/"2025/elements.csv",src/"selected.json"])
        seal(manifest,{p.as_posix():digest(p) for p in paths})
        log(f"H22e Reproduced {len(tables['predictions'])} weather-free historical rows on starts 37 and 42.")
        return
    src=h17_transfer.DEST
    paths=[manifest,src/"complete.json",src/"2026/elements.csv",src/"2026/extract.json",
           h19_transfer.DEST/"complete.json",h21_transfer.DEST/"complete.json"]
    folder=DEST/action
    folder.mkdir(exist_ok=True)
    if (folder/"complete.json").exists():
        verify(folder/"complete.json")
        return
    if action=="supplement":
        verify(DEST/"run/complete.json")
        supplemental(src,2026,models,latest,tables)
    else:
        with patch.object(h12,"OUT",src):
            tracks=h12.tracks(2026)
        weather=read(h12.CLEAN/"weather.json")
        ref={key(r):r for r in load(h21_transfer.DEST/"predictions.csv")}
        for g in read(src/"selected.json")["groups"]:
            file=src/"2026"/(g+".csv")
            assert digest(file)==read(file.with_name(g+"-scores.json"))["table"]
            paths.append(file)
            raw=load(file)
            rows=[r for r in raw if r["status"]=="ok"]
            for status in sorted({r["status"] for r in raw}):
                tables["availability"].append(dict(group=g,status=status,n=sum(r["status"]==status for r in raw)))
            pred=[dict(r,group=g) for r in load(h19_transfer.DEST/(g+".csv"))]
            primary_batch(rows,tracks,pred,models,latest,2026,weather,
                          dict(cohort="H16",group=g,start=20),tables)
        for r in tables["predictions"]:
            np.testing.assert_allclose(r["bounded"],float(ref.pop(key(r))["bounded"]))
        assert not ref
    h21_report.finish(folder,tables,paths)
    log(f"H22e 2026 {action} saved. Inspect availability and scores.")


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in (["rehearse"],["run"],["supplement"]):
        raise ValueError("Use rehearse, run or supplement with assertions enabled")
    with threadpool_limits(limits=1):
        main(sys.argv[1])
