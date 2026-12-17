"""Paired group and cutoff summaries for H21."""
from collections import Counter
import numpy as np
from research.h21 import (ROOT, SOURCES, DATES, read, load, digest, verify, seal, save_csv,
                          h12, radii, col, Path, h16_model, patch)
from research.h18 import metrics

SCOPES = dict(outside=lambda d:abs(d-260)>20,full=lambda d:d>0,
              wide=lambda d:abs(d-260)>40,late=lambda d:d>280)


def summarize(batch):
    return dict(**{k:np.mean([r[k] for r in batch]) for k in
                ("loss","coverage","gap","minimum","median_km","mean_excess")},
                worst=min(r["minimum"] for r in batch),
                **{k:sum(r[k] for r in batch) for k in ("n","windows","low")})


def evaluate(rows,year,weather,meta,tables):
    y,d = col(rows,"error"),col(rows,"day")
    methods,scales = radii(rows,year,weather)
    for i,r in enumerate(rows):
        tables["predictions"].append(dict(**meta,id=r["id"],day=int(d[i]),error=y[i],
                                          **{k:v[i] for k,v in methods.items()}))
    for method,x in methods.items():
        assert np.all(np.isfinite(x)&(x>0))
        wins = []
        for day in sorted(scales):
            idx = d==day
            wins.append(dict(**meta,method=method,day=day,**scales[day],**metrics(y[idx],x[idx])))
        tables["windows"].extend(wins)
        for scope,keep in SCOPES.items():
            idx = keep(d)
            if not idx.any():
                continue
            stats = metrics(y[idx],x[idx])
            rates = [w["coverage"] for w in wins if keep(w["day"])]
            tables["summary"].append(dict(**meta,method=method,scope=scope,**stats,
                gap=abs(stats["coverage"]-.9),minimum=min(rates),windows=len(rates),
                low=sum(v<.8 for v in rates)))


def finish(dest,tables,inputs):
    macro,omissions = [],[]
    summary = tables["summary"]
    for cohort,scope,method in sorted({(r["cohort"],r["scope"],r["method"]) for r in summary}):
        batch = [r for r in summary if (r["cohort"],r["scope"],r["method"])==(cohort,scope,method)]
        meta = dict(cohort=cohort,scope=scope,method=method)
        macro.append(dict(**meta,**summarize(batch)))
        for key in ("group","start"):
            for val in sorted({r[key] for r in batch}):
                subset = [r for r in batch if r[key]!=val]
                if subset:
                    omissions.append(dict(**meta,omit=key,value=val,**summarize(subset)))
    tables.update(macro=macro,omissions=omissions)
    paths = list(inputs)
    for name,table in tables.items():
        path = dest/(name+".csv")
        save_csv(path,table)
        paths.append(path)
    seal(dest/"complete.json",{p.as_posix():digest(p) for p in paths})


def main():
    weather = read(h12.CLEAN/"weather.json")
    tables = dict(predictions=[],windows=[],summary=[],availability=[])
    inputs = [Path(__file__)]
    for cohort in SOURCES:
        out = ROOT/cohort
        for p in [out/"protocol.json",out/"complete.json",*(out/str(s)/"complete.json" for s in DATES)]:
            verify(p)
            inputs.append(p)
        for g in read(out/"selected.json")["groups"]:
            raw = load(out/"2025"/(g+".csv"))
            for status,n in sorted(Counter(r["status"] for r in raw).items()):
                tables["availability"].append(dict(cohort=cohort,group=g,status=status,n=n))
            with patch.object(h16_model,"ROOT",out):
                obs = h16_model.observations(g,2025)
            for s,dates in DATES.items():
                rows = [r for r in load(out/str(s)/"predictions.csv") if r["group"]==g]
                test = [r for r in obs if int(r["day"]) in dates]
                assert [(r["id"],r["day"]) for r in rows]==[(r["id"],r["day"]) for r in test]
                np.testing.assert_allclose(col(rows,"error"),col(test,"sgp4"))
                assert all(h12.utc(2025)+(int(r["day"])-3)*86400<=float(r["origin"]) for r in test)
                evaluate(rows,2025,weather,dict(cohort=cohort,start=s,group=g),tables)
    finish(ROOT,tables,inputs)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    main()
