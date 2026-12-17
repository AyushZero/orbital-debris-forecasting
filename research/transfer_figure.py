"""Two panels distinguish improving numerical dynamics from beating SGP4."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
from research.ablation_paper import EXTERNAL,LATER,NAMES
from research.tle_pool import records

INK="#152f45"
BLUE="#36679a"
TEAL="#006d65"
ORANGE="#b55325"


def main():
    rows=records(EXTERNAL/"verified.csv")
    data={(r["event"],r["model"]):r for r in rows if r["days"]=="30" and r["scope"]=="all"}
    fig,(a,b)=plt.subplots(1,2,figsize=(13.3,5.5),gridspec_kw=dict(width_ratios=[1.1,1]))
    fig.subplots_adjust(left=.152,right=.96,bottom=.25,top=.705,wspace=.27)
    fig.text(.032,.91,"30-day forecasts on three later breakup events",size=18,weight="bold",color=INK)
    fig.text(.032,.835,"All six models scored the same 806 objects. Lower position error means closer agreement with later catalogue fits.",size=10.5,color=INK)
    names=["Fixed drag","Density only","Area encoder","Combined","Orbit decay","SGP4"]
    models=["fixed","density","encoder","joint","energy","sgp4"]
    for i,event in enumerate(LATER):
        y=np.arange(6)+(i-1)*.22
        x=[float(data[event,k]["median_km"]) for k in models]
        count=int(data[event,"joint"]["matched"])
        color=[TEAL,ORANGE,BLUE][i]
        a.scatter(x,y,s=38,marker=["o","s","D"][i],color=color,zorder=3,
                  label=f"{NAMES[event]} ({count})")
        m=data[event,"joint"]
        c,l,h=[float(m[k]) for k in ("median_change_km","low","high")]
        b.plot([l,h],[i,i],lw=3,solid_capstyle="round",color=color)
        b.scatter([c],[i],color=color,s=65,marker=["o","s","D"][i],edgecolor="white",zorder=3)
        b.text(-160,i-.22,f"{NAMES[event]}   {c:+.1f} km",color=INK,fontsize=10,weight="bold")
    a.set_xscale("log")
    a.set_xlim(25,8000)
    a.set_xticks([30,100,300,1000,3000,7000])
    a.xaxis.set_major_formatter(FuncFormatter(lambda x,i:f"{x:,.0f}"))
    a.set_yticks(range(6),names)
    a.set_ylim(5.6,-.65)
    a.set_title("A    Median error in km · logarithmic scale",loc="left",fontsize=11.5,color=INK,pad=15,weight="bold")
    b.set_title("B    Combined minus fixed median error in km",loc="left",fontsize=11.5,color=INK,pad=15,weight="bold")
    b.set_xlim(-165,30)
    b.set_ylim(2.46,-.62)
    b.set_yticks([])
    b.axvline(0,color="#606c77",ls="--",lw=1)
    for ax in (a,b):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0,pad=7,labelsize=9,colors=INK)
        ax.grid(axis="x",color="#dbe2e8",lw=.8)
        ax.set_axisbelow(True)
    a.legend(loc="upper center",bbox_to_anchor=(.43,-.14),ncol=3,frameon=False,fontsize=9,handletextpad=.2,columnspacing=.8)
    fig.text(.032,.043,"Bars show the central 95% of 5,000 paired object bootstrap differences per event. The fitted weights stay fixed across resamples.",fontsize=9.5,color=INK)
    fig.savefig(EXTERNAL/"comparison.pdf")
    fig.savefig(EXTERNAL/"comparison.png",dpi=125)
    plt.close(fig)


if __name__=="__main__":
    main()
