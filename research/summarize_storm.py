"""Create shareable aggregate errors without distributing tracking records."""
import csv
from statistics import median
from pathlib import Path
ROOT=Path("results/storm-v1")


def summarize():
    with (ROOT/"summary.csv").open("w",newline="") as dest:
        writer=csv.writer(dest)
        writer.writerow(["population","days","model","forecasts","median_km","wins_vs_sgp4"])
        for file in ("test","ranges"):
            with (ROOT/(file+".csv")).open() as src:
                rows=[r for r in csv.DictReader(src) if float(r["per"])<300]
            groups={"ANDE-C range":rows} if file=="ranges" else {
                "all debris":rows,"2009 collision":[r for r in rows if r["event"] in {"1997-051","1993-036"}],
                "Cosmos 1408":[r for r in rows if r["event"]=="1982-092"],
                "CZ-6A 2024-140":[r for r in rows if r["event"]=="2024-140"]}
            for name,group in groups.items():
                for h in (1,3,7,30):
                    g=[r for r in group if int(r["h"])==h]
                    if not g:
                        continue
                    for m in ("sgp4","independent","numerical","hybrid","delft_independent","delft_numerical","delft_hybrid"):
                        writer.writerow([name,h,m,len(g),round(median(float(r[m]) for r in g),4),
                                         sum(float(r[m])<float(r["sgp4"]) for r in g)])


if __name__=="__main__":
    summarize()
