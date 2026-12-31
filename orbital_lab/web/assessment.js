import coast from './coast.js'
const $=id=>document.getElementById(id)
const fixed=(x,n=2)=>Number(x).toFixed(n)
const utc=t=>new Date(t*1000).toISOString().replace('T',' ').slice(0,23)+' UTC'
const coords=p=>fixed(p[0],1)+'° lat · '+fixed(p[1],1)+'° lon'
const time=(a,t)=>a.epoch==null?'T + '+fixed(t,3)+' s':utc(a.epoch+t)

function map(canvas,records){
 const ctx=canvas.getContext('2d')
 const w=canvas.width,h=canvas.height
 ctx.fillStyle='#06141a';ctx.fillRect(0,0,w,h)
 function draw(points,color,width){
  ctx.beginPath();ctx.strokeStyle=color;ctx.lineWidth=width
  let last=null
  for(const [lon,lat] of points){
   const x=w*(lon+180)/360,y=h*(90-lat)/180
   if(last==null||Math.abs(x-last)>w/2)ctx.moveTo(x,y)
   else ctx.lineTo(x,y)
   last=x
  }
  ctx.stroke()
 }
 for(const line of coast)draw(line,'#375864',1.6)
 for(const rec of records){
  if(rec.track)draw(rec.track.map(([lat,lon])=>[lon,lat]),'#7fe3ff',3)
  if(rec.point){
   const [lat,lon]=rec.point
   ctx.fillStyle=rec.factor===1?'#ff955a':'#ffdca4'
   ctx.beginPath();ctx.arc(w*(lon+180)/360,h*(90-lat)/180,5,0,2*Math.PI);ctx.fill()
  }
 }
}
function row(parent,title,description,action){
 const item=document.createElement(action?'button':'div')
 item.className='reviewRow'
 for(const [tag,value] of [['b',title],['span',description]]){
  const node=document.createElement(tag)
  node.textContent=value
  item.append(node)
 }
 if(action)item.onclick=action
 parent.append(item)
 return item
}

export function review(root,modal,navigate,download){
 const a=root.assessment
 const seen=a.coverage.filter(c=>c.eligible!=null)
 const scans=seen.length
 modal('<h2>Forecast assessment</h2><p id="period"></p><div id="totals"></div>'+
  '<div id="coverage"></div><p id="reviewNote"></p>'+
  '<div id="comparison"></div><div id="contactRows"></div>'+
  '<h3>Close approaches</h3><input type="search" id="reviewSearch" placeholder="Find object or NORAD ID" aria-label="Search approaches">'+
  '<div id="approaches"></div><h3>Atmospheric entry</h3><div id="descentRows"></div>'+
  '<button id="saveReview" class="wide">Export assessment</button>')
 $('dialog').classList.add('reviewDialog')
 $('dialog').addEventListener('close',()=>$('dialog').classList.remove('reviewDialog'),{once:true})
 $('period').textContent=time(a,0)+' · '+fixed(a.duration/3600,2)+' h · '+root.frame
 for(const [key,value] of [['Catalogue IDs',a.affected],['Close passes',a.encounters.length],['Contacts',a.contacts],['120 km entries',a.entries.length]]){
  row($('totals'),String(value),key)
 }
 for(const s of seen)row($('coverage'),'Segment '+(s.segment+1)+' · '+(s.eligible-s.unavailable)+' / '+s.eligible+' screened',
  s.within+' in screen · '+s.partial+' partial arcs · '+s.shown+' displayed · snapshot '+utc(s.fetched))
 $('reviewNote').textContent=(scans?'Each generation screened against eligible active records. Positions are estimates. ':'Only the supplied or simulated population was screened. ')+
 'Each pair in playback or closest pass per catalogue object per segment. Orange marks show closest-approach locations. Select a result to jump. Assumed radii drive contacts. No calibrated collision probability. '+(a.halt||'')
 if(root.operation?.warning)$('reviewNote').textContent+=' '+root.operation.warning
 if(a.entries.length===128)$('reviewNote').textContent+=' Entry listing reached its 128-object limit.'
 if(a.deviation_km){
  const vals=a.deviation_km.filter(x=>x!=null)
  row($('comparison'),'Supplied vs original trajectory',vals.length?'Maximum sampled difference '+fixed(Math.max(...vals),3)+' km · dashed path shows original':'Original path unavailable')
 }
 for(const hit of root.contacts||[])row($('contactRows'),'Contact · '+hit.parents.join(' + '),
  time(a,hit.elapsed_s)+' · '+fixed(hit.altitude_km)+' km · '+hit.resolved+' pieces',()=>navigate(hit.generation,0))
 const details=$('approaches')
 function show(){
  const q=$('reviewSearch').value.toLowerCase()
  const rows=a.encounters.filter(r=>[r.source,r.other,r.name].join(' ').toLowerCase().includes(q))
  details.replaceChildren()
  if(!rows.length)row(details,'No matching passes','Coverage and model uncertainty limit this result.')
  let n=0
  function more(){
   for(const h of rows.slice(n,n+40))row(details,h.source+' → '+h.other+' '+(h.name||''),
     time(a,h.elapsed)+' · '+fixed(h.km*1000,1)+' m · '+fixed(h.speed,3)+' km/s'+(h.edge?' · window edge':''),()=>navigate(h.segment,h.t,h))
   n+=40
   if(n<rows.length){
    const btn=row(details,'More results',String(rows.length-n)+' remaining',()=>{btn.remove();more()})
   }
  }
  more()
 }
 $('reviewSearch').oninput=show;show()
 const box=$('descentRows')
 if(!a.entries.length)row(box,'No confirmed downward crossings','Only numerical arcs with an Earth clock are eligible.')
 else row(box,'Intact-body sensitivity only','Rotating sphere, fixed MSIS reference, constant area and drag coefficient 2.2. No ablation, lift, winds, terrain or survival prediction. Dots are illustrative surface endpoints under three drag assumptions, not a probability region. Up to four bodies continued for one hour.')
 for(const r of [...a.entries].sort((a,b)=>a.utc-b.utc)){
  row(box,r.id+' · '+utc(r.utc),coords(r.point)+' at 120 km',()=>navigate(r.segment,r.t,{source:r.id}))
  if(!r.cases.length)continue
  const c=document.createElement('canvas')
  c.width=1000;c.height=500;c.className='groundMap'
  box.append(c);map(c,r.cases)
  for(const v of r.cases)row(box,fixed(v.factor)+'× drag',v.point?coords(v.point)+' · '+fixed(v.seconds,0)+' s after crossing':v.status+' · no surface solution')
 }
 $('saveReview').onclick=()=>download({assessment:a,contacts:root.contacts||[],operation:root.operation,config:root.config},'odyssey-assessment',true)
}
