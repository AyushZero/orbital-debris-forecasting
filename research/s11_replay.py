"""Post hoc decomposition of two S11 development outcomes."""
from pathlib import Path
import numpy as np
from research.s11_origin import ROOT, o, history, track


def main():
    dest = ROOT/"replay"
    dest.mkdir(exist_ok=True)
    files = [ROOT/"dev/inputs.json", ROOT/"dev/complete.json", ROOT/"report-v2/complete.json"]
    for f in files:
        o.g.verify(f)
    o.receipt(dest/"inputs.json",files+[Path(__file__)])
    net, weather = o.setup()
    rows = []
    for k in ("29908","36082"):
        r = o.read(ROOT/"dev"/(k+".json"))
        x, target = history(track(r["cloud"],k))
        assert x[-1,0]==r["origin"]
        dt = target[0]-x[-1,0]
        saved = {s["method"]:s["km"] for s in r["scores"]}
        for m in ("coupled","prior","splice"):
            state, original_area = r["starts"][m]
            for source in ("coupled","prior"):
                a = r["starts"][source][1]
                start = np.r_[r["origin"],state][None]
                y = o.predict(start,a,{"m":np.zeros(3)},net,weather,{0:dt})["m",0]
                km = o.g.FAIL_KM if y is None else np.linalg.norm(o.rtn(y,target[1:7]))
                if a==original_area:
                    np.testing.assert_allclose(km,saved[m],atol=1e-6,rtol=1e-9)
                rows.append(dict(id=k,start=m,source=source,area=a,failed=int(y is None),km=km))
    o.save_csv(dest/"individual.csv",rows)
    o.receipt(dest/"complete.json",[dest/"inputs.json",dest/"individual.csv"])


if __name__=="__main__":
    main()
