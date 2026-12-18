"""Offline interactive view of saved trajectories, with no browser dependencies."""
import csv
import json
import sys
from pathlib import Path
import numpy as np


def render(folder):
    with np.load(folder/"tracks.npz") as archive:
        xyz = archive["xyz_m"]/1000
        ref = archive["reference_m"]/1000
        time = archive["seconds"]/3600
    with (folder/"recovery.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["model"]=="individual"]
    assert xyz.shape == (len(rows),len(time),3)
    # In-plane angle in the reference orbit, using a centered chord for orientation.
    radial = ref/np.linalg.norm(ref,axis=1)[:,None]
    normal = np.cross(radial,np.gradient(ref,axis=0))
    normal /= np.linalg.norm(normal,axis=1)[:,None]
    along = np.cross(normal,radial)
    angle = np.arctan2((xyz*along).sum(2),(xyz*radial).sum(2))
    arc = angle*np.linalg.norm(ref,axis=1)
    height = np.linalg.norm(xyz,axis=2)-np.linalg.norm(ref,axis=1)
    distance = np.linalg.norm(xyz-ref,axis=2)
    points = np.stack([arc,height,distance],axis=2).round(3)
    data = dict(points=points.tolist(),time=time.tolist(),
                area=[float(r["area_m2kg"]) for r in rows],
                limits=np.ceil(np.abs(points[:,:,:2]).max(axis=(0,1))).clip(1).tolist())
    html = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Fragment motion | Synthetic run</title>
<style>
body{background:#091828;color:#eef5fc;font:16px system-ui;max-width:980px;margin:4vh auto;padding:0 4%}
p,small,text{color:#b6c9dc;fill:#b6c9dc} strong,output{color:#75e6cc}
svg{width:100%;background:#10253b;border-radius:14px;margin:16px 0}
input{width:100%;accent-color:#75e6cc} select{padding:6px} line{stroke:#426079}
</style>
<small>ORBIT LAB &nbsp; / &nbsp; SYNTHETIC BREAKUP</small>
<h1>Fragment motion over 24 hours</h1>
<p>Relative to an intact reference orbit. The axes use different scales. Vertical position shows
the difference in orbital radius. The distance below includes out-of-plane motion.</p>
<label>Highlight <select id="pick"></select></label> &emsp;<output id="clock"></output>
<svg viewBox="0 0 900 420" id="plot" role="img" aria-label="Positions relative to reference orbit"></svg>
<label>Time since release · 10 minute samples<input id="step" type="range" min="0" value="35"></label>
<p id="readout"></p><small>J2 and drag · Prescribed atmosphere · Synthetic fragment properties · No collision probabilities</small>
<script>
const d=DATA, el=id=>document.getElementById(id), pick=el('pick'), step=el('step');
step.max=d.time.length-1;
d.points.forEach((_,i)=>pick.add(new Option('Fragment '+i,i)));
function draw(){
 const t=+step.value, k=+pick.value, [a,b]=d.limits;
 let s='<line x1="80" x2="860" y1="195" y2="195"/><line x1="470" x2="470" y1="30" y2="360"/>';
 s+='<text x="20" y="24">Radius difference ±'+b+' km</text><text x="300" y="400">Along orbit ±'+a+' km</text>';
 const xy=p=>[470+390*p[0]/a,195-165*p[1]/b];
 s+='<polyline fill="none" stroke="#75e6cc" opacity=".5" points="'+d.points[k].slice(0,t+1).map(p=>xy(p).join(',')).join(' ')+'"/>';
 d.points.forEach((track,i)=>{
 const [x,y]=xy(track[t]);
 s+='<circle cx="'+x+'" cy="'+y+'" fill="'+(i==k?'#75e6cc':'#fcb675')+'" r="'+(i==k?8:5)+'"><title>Fragment '+i+'</title></circle>';
 });
 el('plot').innerHTML=s;
 el('clock').textContent=d.time[t].toFixed(2)+' hours · '+(d.time[t]<=6?'fitting period':'forecast period');
 el('readout').textContent='Injected area/mass '+d.area[k].toFixed(5)+' m²/kg · Reference distance '+d.points[k][t][2].toFixed(2)+' km';
}
step.oninput=pick.onchange=draw;draw();
</script>"""
    (folder/"viewer.html").write_text(html.replace("DATA",json.dumps(data,allow_nan=False)),encoding="utf8")


if __name__ == "__main__":
    render(Path(sys.argv[1]) if len(sys.argv)>1 else Path("results/simulator-v1/seed7-n12-rms10"))
