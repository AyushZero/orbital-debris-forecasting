"""Verify pooled scores, claims and timing, then render the temporal transfer figure."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from research.calendar_data import OUT,YEARS,DAYS,DAY,load,read,save,seal,digest
from research.calendar_eval import col,measure,before,choose,simple_gate,OLD

NAMES={"noaa16":"NOAA 16","cosmos1275":"Cosmos 1275","fregat":"Fregat","dmsp13":"DMSP F13"}


def audit(folder):
    receipt=read(folder/"complete.json")
    for k,h in receipt["tables"].items():
        assert digest(folder/(k+".csv"))==h
    rows=load(folder/"predictions.csv")
    assert len(rows)==receipt["n"]==len({(r["day"],r["id"]) for r in rows})
    metrics=load(folder/"metrics.csv")
    y=col(rows,"sgp4")
    windows=[]
    for d in DAYS:
        sample=[r for r in rows if int(r["day"])==d]
        if not sample: continue
        past=before(windows,min(col(sample,"origin")))
        policy=read(folder/f"decision-{d}.json")
        method=simple_gate(past)
        assert policy["restricted"]==method and all(r["restricted"]==r[method] for r in sample)
        if policy["modern"]:
            assert policy["choice"]==choose(past) and all(r["adaptive"]==r[policy["choice"]] for r in sample)
        windows.append(sample)
    g=folder.name
    output=dict(year=int(folder.parent.name),group=g,n=len(y),ids=len({r["id"] for r in rows}))
    for r in metrics:
        if r["window"]!="pooled": continue
        m=r["method"]
        median=np.median(col(rows,m))
        assert np.isclose(median,float(r["median"]))
        output[m]=median
    for m in ("smooth","restricted","adaptive"):
        if m in output: output[m+"_pct"]=100*(output[m]/output["sgp4"]-1)
    table=[]
    if "intervals" in receipt["tables"]:
        stats=load(folder/"intervals.csv")
        for r in stats:
            if r["window"]!="pooled": continue
            m=r["method"]
            x=col(rows,m)
            scores=measure(y,x)
            assert all(np.isclose(scores[k],float(r[k])) for k in scores)
            coverage=[float(v["coverage"]) for v in stats if v["window"]!="pooled" and v["method"]==m]
            table.append(dict(year=output["year"],group=g,method=m,**scores,min_cov=min(coverage),max_cov=max(coverage)))
    return output,table


def plot(pos,unc):
    fig,axes=plt.subplots(1,2,figsize=(11,5.3))
    fig.subplots_adjust(left=.145,right=.96,wspace=.18,top=.76,bottom=.25)
    fig.text(.03,.912,"How well did the forecasts transfer to later years?",size=16,weight="bold",color="#12364c")
    fig.text(.03,.843,"30-day forecasts for four previously studied groups. Negative changes indicate lower position discrepancy.",size=10)
    for ax in axes:
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0,pad=5,labelsize=9)
        ax.grid(axis="x",alpha=.24)
        ax.set_axisbelow(True)
        ax.set_ylim(-.55,3.55)
    a,b=axes
    a.set_title("A    Median change from SGP4 (%)",loc="left",size=11,weight="bold")
    b.set_title("B    Frozen ML radius coverage (%)",loc="left",size=11,weight="bold")
    a.set_yticks([3,2,1,0],list(NAMES.values()))
    b.set_yticks([])
    a.axvline(0,color="#5c6974",lw=1)
    b.axvline(90,color="#556879",ls="--",lw=1)
    for i,g in enumerate(NAMES):
        for j,y in enumerate((2024,2025)):
            p,=[r for r in pos if r["group"]==g and r["year"]==y]
            q,=[r for r in unc if r["group"]==g and r["year"]==y and r["method"]=="sgp4_frozen"]
            z=3-i+.16-.32*j
            c=["#036c7c","#b75326"][j]
            a.plot([p["restricted_pct"],p["adaptive_pct"]],[z,z],color=c,lw=1)
            for m,s in (("restricted","o"),("adaptive","D")):
                a.scatter(p[m+"_pct"],z,s=42 if s=="o" else 26,marker=s,edgecolors=c,
                          facecolors="white" if s=="o" else c,zorder=3,label=f"{y} "+("simple" if s=="o" else "full") if not i else None)
            b.plot([100*q["min_cov"],100*q["max_cov"]],[z,z],c=c,lw=2)
            b.scatter(100*q["coverage"],z,c=c,s=46,label=str(y) if not i else None,zorder=3)
    for ax in axes:
        ax.legend(ncol=2,fontsize=9,frameon=False,loc="upper center",bbox_to_anchor=(.5,-.10))
    fig.text(.03,.027,"Simple uses only non-learned corrections. Panel B shows the range across windows and pooled coverage per group. Target 90%.",fontsize=9)
    for ext in ("png","pdf"):
        fig.savefig(OUT/("comparison."+ext),dpi=100)
    plt.close(fig)


def main():
    pos=[]
    unc=[]
    for year in YEARS:
        for g in read(OUT/str(year)/"data.json")["groups"]:
            row,stats=audit(OUT/str(year)/g)
            pos.append(row)
            unc.extend(stats)
    assert len(pos)==14 and len(unc)==64
    save(OUT/"positions.csv",sorted(pos,key=lambda r:-len(r)))
    save(OUT/"radii.csv",unc)
    plot(pos,unc)
    seal(OUT/"reported.json",{k:digest(OUT/k) for k in ("positions.csv","radii.csv","coverage.csv")})


if __name__=="__main__":
    main()
