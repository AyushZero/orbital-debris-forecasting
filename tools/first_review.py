"""Render the first-review handout from tracked aggregate CSVs only."""
import csv
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/"examples/first_review"
INK, TEAL, RED, MUTED, LINE = "#122e45", "#007766", "#a64123", "#496275", "#d6e2e6"
plt.rcParams.update({"font.family":"DejaVu Sans", "pdf.fonttype":42})


def rows(name, **filters):
    with (DATA/(name+".csv")).open() as stream:
        return [r for r in csv.DictReader(stream) if all(r[k]==str(v) for k,v in filters.items())]


def one(name, **filters):
    row, = rows(name, **filters)
    return row


def point(model, h, panel="sync", cloud="all", file="trajectory"):
    return float(one(file, panel=panel, cloud=cloud, model=model, h=h)["median"])


def geometry(model, field):
    a = rows("geometry", group="stable", model=model, h=180)
    assert {r["cloud"] for r in a} == {"cosmos2251","cosmos1408","iridium","fengyun"}
    assert sum(int(r["matched"]) for r in a)==1459
    return mean(float(r[field]) for r in a)


def text(x,y,s,size=15,color=INK,bold=False,right=False):
    plt.gcf().text(x/1280,1-y/720,s,color=color,fontsize=size,
                   fontweight="bold" if bold else "normal",va="top",ha="right" if right else "left")


def rect(x,y,w,h,col):
    fig = plt.gcf()
    fig.add_artist(Rectangle((x/1280,1-(y+h)/720),w/1280,h/720,
                   transform=fig.transFigure,facecolor=col,linewidth=0))


def page(i,section,title,sub):
    plt.figure(figsize=(16,9),facecolor="#f9fbfc")
    rect(0,0,1280,7,TEAL)
    text(55,34,"ORBITAL DEBRIS     /     FIRST PROJECT REVIEW",11,TEAL,True)
    text(1225,34,section.upper(),11,MUTED,True,True)
    text(55,79,title,29,INK,True)
    text(55,136,sub,16,MUTED)
    rect(55,667,1170,1,LINE)
    text(55,681,"Physics-Informed Neural ODE Modeling of Satellite Collision Debris",11,MUTED)
    text(1225,681,f"{i:02}   /   04",11,TEAL,True,True)


def finish(pdf):
    pdf.savefig(plt.gcf())
    plt.close()


def build():
    with PdfPages(ROOT/"FIRST_REVIEW.pdf",metadata={"Title":"Physics-Informed Neural ODE Modeling of Satellite Collision Debris","CreationDate":None}) as pdf:
        page(1,"Question and method","Can one atmosphere explain a cloud of fragments?",
             "Test whether a shared density correction and fragment-specific area-to-mass ratios improve a held-out breakup forecast.")
        for i,(label,body) in enumerate([
            ("01   Historical orbits","A 7–14 day history of catalogue\nelements describes each fragment.\nLater records serve as references."),
            ("02   Physics-informed ODE","A set encoder estimates effective A/m.\nNeural controls set drag and memory.\nOrbital dynamics advance each state."),
            ("03   Two evaluations","Compare individual positions against\nSGP4. Compare whole clouds at a\ncommon epoch against fixed drag.")]):
            x = 55+397*i
            rect(x,208,375,172,"#e6f2ef" if i==1 else "#eaf0f4")
            text(x+18,229,label,16,TEAL,True)
            text(x+18,276,body,14)
        text(55,420,"Four populations, three event holdouts",20,INK,True)
        text(55,473,"2007     Fengyun-1C",16,TEAL,True)
        text(442,473,"2009     Iridium-33 + Cosmos-2251",16,TEAL,True)
        text(930,473,"2021     Cosmos-1408",16,TEAL,True)
        text(55,530,"The two 2009 parents stay together. Five neural seeds contribute to each event forecast.\nThe synchronized panel starts 120 days after each breakup. The original panel uses fragment-specific starts.",15)
        text(55,612,"These are retrospective development comparisons. Independent density data do not independently verify debris positions.",13,RED,True)
        finish(pdf)

        page(2,"Individual trajectories","The advantage over SGP4 depends on the panel",
             "Median 3D position error in kilometres. Lower is better. Failed forecasts receive a 20,000 km penalty.")
        for j,(panel,title) in enumerate([("sync","Synchronized starts"),("original","Original starts")]):
            x = 55+600*j
            text(x,204,title,19,INK,True)
            for i,h in enumerate([30,90,180]):
                text(x+350+105*i,262,f"{h} d",14,MUTED,True,True)
            for row,(key,name) in enumerate([("fixed","Fixed drag"),("sgp4","SGP4"),("adaptive","Adaptive drag"),("calibrated","Calibrated blend")]):
                y=308+row*48
                if row==3:
                    rect(x-6,y-10,578,44,"#e2f2ee")
                col = TEAL if row==3 else INK
                text(x,y,name,16,col,row==3)
                for i,h in enumerate([30,90,180]):
                    text(x+350+105*i,y,f"{point(key,h,panel):,.0f}",16,col,row==3,True)
            text(x,511,"Forecasts",13,MUTED)
            for i,h in enumerate([30,90,180]):
                n = int(one("trajectory",model="sgp4",cloud="all",h=h,panel=panel)["n"])
                text(x+350+105*i,511,f"{n:,}",13,MUTED,False,True)
        text(55,574,"At 180 days the blend gains 594 km on synchronized starts and loses 67 km on original starts.",17,INK,True)
        text(55,621,"Paired 95% bootstrap intervals for blend minus SGP4 are [−881, −232] km and [−126, +244] km, respectively.",14,MUTED)
        finish(pdf)

        page(3,"Cloud evolution","Cloud shape improves more than cloud location",
             "180-day synchronized forecasts. Equal weight per population, with 1,459 fragments valid across all compared paths.")
        for j,(key,name,col) in enumerate([("fixed","Fixed drag",MUTED),("sgp4","SGP4",INK),("calibrated_mixture","25-path mixture",TEAL)]):
            rect(55+226*j,198,17,17,col)
            text(82+226*j,197,name,14,col,True)
        for i,(field,label,unit) in enumerate([("centroid_km","Centroid error","km"),("axis_w1_km","Cartesian W1","km"),
                ("angular_w1_deg","Angular W1","degrees"),("altitude_w1_km","Altitude W1","km")]):
            x,y=55+600*(i%2),250+164*(i//2)
            text(x,y,label+"   /   "+unit,15,INK,True)
            values = [geometry(m,field) for m in ("fixed","sgp4","calibrated_mixture")]
            for j,(v,col) in enumerate(zip(values,[MUTED,INK,TEAL])):
                w = 450*v/max(values)
                rect(x,y+37+29*j,w,16,col)
                text(x+w+9,y+34+29*j,f"{v:.2f}" if i>=2 else f"{v:.0f}",14,col,True)
        text(55,576,"W1 measures the distance between distributions. Each chart starts at zero and uses its own scale.",15,MUTED)
        text(55,618,"At 90 days the mixture still trails SGP4 on angular W1, 4.56° versus 4.17°.",15,RED,True)
        finish(pdf)

        page(4,"Evidence and limits","Fragment-specific drag made the largest difference",
             "Matched 180-day synchronized experiment. Initial drag and memory stay the same across all four cases.")
        for i,(k,label) in enumerate([("constant","Fixed A/m"),("external","Fixed A/m + density"),("anchored","Estimated A/m"),("calibrated","Estimated A/m + density")]):
            v=point(k,180,file="factor_trajectory")
            y=204+62*i
            text(55,y,label,15,INK,i==3)
            rect(373,y,640*v/5500,23,TEAL if i>=2 else MUTED)
            text(1125,y,f"{v:,.0f} km",16,INK,True,True)
        rect(55,462,1170,1,LINE)
        for j,(label,body) in enumerate([
            ("Physical interpretation","Drag depends on density times A/m.\nIndependent density helps set the scale.\nTrue fragment A/m remains unverified."),
            ("Uncertainty","The nominal 80% region covered 59%\nof synchronized targets at 180 days.\nWider regions still limit practical use."),
            ("Failure case","Cosmos-1408 median error reached\n9,970 km versus 8,934 km for SGP4.\nPhase drift remains unresolved.")]):
            x=55+j*396
            text(x,495,label,16,TEAL,True)
            text(x,537,body,14)
        text(55,627,"Evidence files and benchmark definitions are linked in FIRST_REVIEW.md. No operational collision-risk claim.",13,MUTED)
        finish(pdf)


if __name__=="__main__":
    build()
