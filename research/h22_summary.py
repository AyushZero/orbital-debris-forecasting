"""Verify training overlaps, summarize paired date failures, draw the research figure."""
import numpy as np
import matplotlib.pyplot as plt
from research.h22_audit import ROOT,SOURCES,load,read,digest,verify,seal,save_csv,col,Path,key

METHODS={"H21 bounded":(0,"bounded"),"H22 guard":(0,"guard"),
         "Direct":(1,"full"),"Direct + shock":(1,"reinforced"),"Simple direct":(1,"base")}


def main():
    checks=[]
    paths=[Path(__file__),ROOT/"transfer-v2/inputs.json"]
    verify(paths[-1])
    for c,src in SOURCES.items():
        for g in read(src/"selected.json")["groups"]:
            train=ROOT/"train"/(g+".csv")
            verify(train.with_suffix(".json"))
            ref=src/"2024"/(g+".csv")
            assert digest(ref)==read(ref.with_name(g+"-scores.json"))["table"]
            paths.extend([train,ref])
            old={(r["id"],r["day"]):r for r in load(ref) if r["status"]=="ok"}
            data=[r for r in load(train) if int(r["day"])%40==0]
            assert len(old)==len(data)
            delta=[]
            for r in data:
                t=old.pop((r["id"],r["day"]))
                assert float(t["origin"])==float(r["origin"])
                delta.append(abs(float(t["sgp4"])-float(r["target"])))
            assert not old and max(delta)<1e-7
            checks.append(dict(group=g,n=len(data),max_abs_km=max(delta)))
    print("Training replay",sum(r["n"] for r in checks),max(r["max_abs_km"] for r in checks))
    events,summary=[],[]
    for part in ("development","shifted"):
        folders=[p/("scores-"+part) for p in (ROOT,ROOT/"direct")]
        for f in folders:
            verify(f/"complete.json")
            paths.append(f/"complete.json")
        x,y=[load(f/"predictions.csv") for f in folders]
        assert list(map(key,x))==list(map(key,y))
        np.testing.assert_array_equal(col(x,"learned"),col(y,"full"))
        windows=[load(f/"windows.csv") for f in folders]
        macro=[load(f/"macro.csv") for f in folders]
        for name,(i,m) in METHODS.items():
            for r in macro[i]:
                if r["method"]==m and r["scope"]=="full":
                    summary.append(dict(r,model=name,part=part))
            if part=="development":
                for d in ("122","317"):
                    rows=[r for r in windows[i] if r["method"]==m and r["day"]==d]
                    assert len(rows)==17
                    events.append(dict(day=d,model=name,coverage=col(rows,"coverage").mean(),
                        loss=col(rows,"loss").mean(),worst=col(rows,"coverage").min(),
                        **{r["group"]:r["coverage"] for r in rows}))
    for name,table in (("overlap",checks),("failures",events),("comparison",summary)):
        path=ROOT/(name+".csv")
        save_csv(path,table)
        paths.append(path)
    fig,axes=plt.subplots(1,3,figsize=(12,4),layout="constrained")
    for ax,k,title,labels in zip(axes,("coverage","minimum","loss"),
            ("Coverage on failure dates (%)","Mean worst-window coverage (%)","Pinball loss (km, lower is better)"),
            (("122","317"),("H16","H20"),("H16","H20"))):
        for j,label in enumerate(labels):
            rows=[r for r in events if r["day"]==label] if k=="coverage" else [
                r for r in summary if r["part"]=="shifted" and r["cohort"]==label]
            x=col(rows,k)*(1 if k=="loss" else 100)
            ax.scatter(x,np.arange(len(x))+(j-.5)*.19,label=("Day " if k=="coverage" else "")+label,
                       c=("#006d77","#b94c1d")[j],marker=("o","D")[j],s=42)
        ax.set_yticks(range(len(METHODS)),list(METHODS) if k=="coverage" else [""]*len(METHODS))
        if k=="coverage":
            ax.axvline(90,color="#777777",ls="--",lw=1)
        ax.set_ylim(4.5,-.5)
        ax.set_title(title,fontsize=11)
        ax.legend(loc="upper center",bbox_to_anchor=(.5,0),ncol=2,frameon=False)
        ax.grid(axis="x",alpha=.22)
        ax.spines[["top","right","left"]].set_visible(False)
    for suffix in ("png","svg"):
        fig.savefig(ROOT/("comparison."+suffix),dpi=180)
    seal(ROOT/"summary.json",{p.as_posix():digest(p) for p in paths})


if __name__=="__main__":
    main()
