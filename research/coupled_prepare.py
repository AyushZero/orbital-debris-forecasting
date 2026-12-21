from research.raw_cv import collect
from research.coupled_ode import ROOT,json,Path,np,prepare


def histories(rows):
    arcs={}
    for folder in ("triad-v1","triad-low-v1","prop-v1","delft-v1","storm-v1"):
        for file in sorted(Path("results",folder).glob("arcs-*.json")):
            for r in json.loads(file.read_text()):
                if 155<=r["per"]<300 and r["targets"]:
                    arcs.setdefault(r["tle"][-1][0],r["tle"])
    return [arcs[r["pair"][0]] for r in rows]


if __name__=="__main__":
    rows=collect()
    x,s,z=prepare(rows,histories(rows))
    np.savez(ROOT/"inputs.npz",x=x.numpy(),s=s.numpy(),z=z.numpy(),keys=[(r["id"],r["epoch"],str(r["h"])) for r in rows])
    print(x.shape,z.shape)
