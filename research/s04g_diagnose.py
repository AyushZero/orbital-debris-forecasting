"""Descriptive post-fit interactions, conditional on complete forecasts."""
from pathlib import Path
import numpy as np
from research.s04g_state import ROOT,g,load,save_csv,receipt


def main():
    g.verify(ROOT/"report.json")
    cases = {r["id"]:r for r in load(ROOT/"cases.csv")}
    rows = []
    for panel in ("early","transfer"):
        scores = load(ROOT/panel/"individual.csv")
        by = {(s["id"],s["method"]):s for s in scores}
        for r in scores:
            if r["method"]!="control_fit":
                continue
            k = r["id"]
            other = by[k,"fixed_fit"]
            base = by[k,"control"]
            ok = other["status"]==r["status"]=="ok"
            success = r["failed"]==base["failed"]=="0"
            rows.append(dict(panel=panel,id=k,cloud=r["cloud"],status=r["status"],
                clipped=r.get("clipped",""),condition=r.get("condition",""),
                area=r["area"],dp=r["dp"],dp_fixed=other["dp"],
                switch=int(float(r["dp"])*float(other["dp"])<0) if ok else "",
                delta=float(r["km"])-float(base["km"]) if success else "",
                along_delta=abs(float(r["along"]))-abs(float(base["along"])) if success else "",
                km=r["km"],raw=base["km"],perigee=cases[k]["perigee"],apogee=cases[k]["apogee"]))
    save_csv(ROOT/"diagnostics.csv",rows)
    receipt(ROOT/"diagnostics.json",[ROOT/"report.json",ROOT/"diagnostics.csv",Path(__file__)])
    for panel in ("early","transfer"):
        part = [r for r in rows if r["panel"]==panel]
        switches = [r["switch"] for r in part if r["switch"]!=""]
        print(panel,"sign changes",sum(switches),len(switches))
        for clip in ("1","0",""):
            sub = [r for r in part if r["clipped"]==clip and r["delta"]!=""]
            if sub:
                print("clip",clip,len(sub),np.median([r["delta"] for r in sub]),
                      np.median([r["along_delta"] for r in sub]))
        for r in sorted(part,key=lambda r:float(r["km"]),reverse=True)[:4]:
            print(r["id"],r["status"],r["km"],r["raw"],r["perigee"],r["apogee"])


if __name__=="__main__":
    main()
