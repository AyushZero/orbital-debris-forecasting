import coast from './coast.js'
import {state} from './globe.js'

const $=id=>document.getElementById(id)
const W=1800,H=900,rad=180/Math.PI,omega=7.292115e-5
const colors={start:'#85edff',contact:'#ff7943',entry:'#ffd46d',pass:'#c5a7ff',end:'#8be9b4'}
const wrap=x=>((x+180)%360+360)%360-180
const project=(lon,lat)=>[(lon+180)*W/360,(90-lat)*H/180]
const clock=seconds=>{
 const t=Math.round(seconds)
 return [Math.floor(t/3600),Math.floor(t/60)%60,Math.floor(t)%60].map(n=>String(n).padStart(2,'0')).join(':')
}
const stamp=(epoch,t)=>epoch==null?'Relative time only':new Date((epoch+t)*1000).toISOString().replace('T',' ').replace('Z',' UTC')
function ground(p,rotation){
 const [x,y,z]=p
 return project(wrap((Math.atan2(y,x)-rotation)*rad),Math.atan2(z,Math.hypot(x,y))*rad)
}
// Split at the antimeridian so a short pass never draws across the world.
function line(path,a,b){
 if(!a){path.moveTo(...b);return}
 if(Math.abs(b[0]-a[0])>W/2){
  const edge=a[0]>W/2?W:0
  const f=(edge-a[0])/(b[0]+2*edge-W-a[0])
  const y=a[1]+f*(b[1]-a[1])
  path.lineTo(edge,y);path.moveTo(W-edge,y)
 }
 path.lineTo(...b)
}
function compile(root){
 const a=root.assessment,events=[],tracks=[],segments=[],paths=new Map()
 const add=(type,t,xy,title,detail,ids=[],tag='')=>{
  if(xy?.every(Number.isFinite))events.push({type,t,xy,title,detail,ids,tag})
 }
 const key=(n,id)=>n+' / '+id
 const participant=new Set((root.contacts||[]).flatMap(c=>c.parents))
 const arrivals=new Map(a.entries.map(r=>[key(r.segment,r.id),project(r.point[1],r.point[0])]))
 let offset=0,d=root
 while(d){
  const n=segments.length
  const ids=new Map(d.objects.map((o,i)=>[o.id,i]))
  segments.push({d,ids})
  const timeAt=k=>k===d.states.length-1?d.duration:k*d.step
  for(let i=0;i<d.objects.length;i++){
   const o=d.objects[i],id=key(n,o.id)
   const path=new Path2D()
   let prev=null,first=null,last=null
   for(let k=0;k<d.states.length;k++){
    const p=d.states[k][i]
    if(!p){prev=null;continue}
    const pt=ground(p,d.rotation+omega*timeAt(k))
    line(path,prev,pt)
    first??=pt;prev=last=pt
   }
   if(!first)continue
   if(arrivals.has(id))line(path,last,arrivals.get(id))
   const main=participant.has(o.id)||(!n&&!i)
   const item={path,id:o.id,n,main,body:o}
   tracks.push(item);paths.set(id,item)
  }
  if(n===0){
   const e=d.event,kind=e?.operation||d.config.kind
   const title={directed:'Directional breakup',detach:'Component release',incoming:'Incoming object',collision:'Forced collision',breakup:'Breakup',update:'Trajectory update',add:'Object added'}[kind]||'Run starts'
   const initial=e?.center_si&&kind!=='incoming'?ground(e.center_si,d.rotation):tracks[0]?.first
   const source=e?.operation?d.objects[0].id:d.config.target||d.objects[0].id
   add('start',0,initial,title+' · '+source,d.release?.law?.resolved&&kind!=='incoming'&&!e?.operation?
    d.release.law.resolved+' resolved pieces':'Initial state', [key(0,d.objects[0].id)],'S')
  }
  offset+=d.duration
  d=d.next
 }
 for(const c of root.contacts||[]){
  const n=c.generation-1
  add('contact',c.elapsed_s,ground(c.position_km,root.rotation+omega*c.elapsed_s),
   'Collision '+c.generation+' · '+c.parents.join(' + '),
   c.altitude_km.toFixed(1)+' km altitude · '+(c.relative_m_s/1000).toFixed(3)+' km/s · '+c.regime+' · '+c.resolved+' pieces',
   c.parents.map(id=>key(n,id)),String(c.generation))
 }
 for(const r of a.entries){
  const id=key(r.segment,r.id)
  add('entry',a.coverage[r.segment].offset+r.t,arrivals.get(id),'Atmospheric entry · '+r.id,
   'Descending through 120 km · segment '+(r.segment+1),[id])
 }
 for(const h of a.encounters){
  const {d,ids}=segments[h.segment]
  const i=ids.get(h.source),j=ids.get(h.other)
  const p=h.position??(i!=null?state(d,h.t,i):null)
  if(!p)continue
  const q=j!=null?state(d,h.t,j):null
  const at=q&&!h.position?p.slice(0,3).map((x,k)=>(x+q[k])/2):p
  add('pass',h.elapsed,ground(at,d.rotation+omega*h.t),(h.edge?'Window minimum':'Close approach')+' · '+h.source+' / '+h.other,
   (h.km*1000).toFixed(1)+' m separation · '+h.speed.toFixed(3)+' km/s'+(h.name?' · '+h.name:''),
   [key(h.segment,h.source),key(h.segment,h.other)])
 }
 const last=segments.at(-1).d
 const i=last.states.at(-1).findIndex(Boolean)
 if(i>=0)add('end',offset,ground(last.states.at(-1)[i],last.rotation+omega*last.duration),
  (a.halt?'Run halted':'Window ends')+' · '+last.objects[i].id,a.halt||'One surviving reference track',[key(segments.length-1,last.objects[i].id)],'E')
 events.sort((a,b)=>a.t-b.t)
 return {events,tracks,paths}
}

function backdrop(base,tracks,z,x,y){
 const ctx=base.getContext('2d')
 ctx.setTransform(z,0,0,z,-x*z,-y*z)
 ctx.fillStyle='#061117';ctx.fillRect(0,0,W,H)
 ctx.lineWidth=1/z;ctx.strokeStyle='#12262d'
 ctx.beginPath()
 for(let x=0;x<=W;x+=150){ctx.moveTo(x,0);ctx.lineTo(x,H)}
 for(let y=0;y<=H;y+=150){ctx.moveTo(0,y);ctx.lineTo(W,y)}
 ctx.stroke()
 const land=new Path2D()
 for(const ring of coast){
  let prev=null
  for(const point of ring){
   const xy=project(...point)
   line(land,prev,xy);prev=xy
  }
 }
 ctx.strokeStyle='#41616a';ctx.lineWidth=1.6/z;ctx.stroke(land)
 for(const main of [false,true]){
  ctx.lineWidth=(main?2.6:1.4)/z
  ctx.strokeStyle=main?'#80e8ffbf':'#71bcd333'
  for(const r of tracks)if(r.main===main)ctx.stroke(r.path)
 }
}

export function overview(root,modal){
 const a=root.assessment,{events,tracks,paths}=compile(root)
 modal('<h2>Full run map</h2><div id="atlasTitle"></div>'+
  '<div id="atlasGrid"><div class="atlasPlot"><div id="mapKeys"></div>'+
  '<div id="mapTools"><button id="mapMinus" aria-label="Zoom map out">−</button><output id="mapZoom"></output><button id="mapPlus" aria-label="Zoom map in">+</button><button id="mapFit">Fit world</button><span>Scroll or pinch to zoom · drag to pan</span></div>'+
  '<canvas id="runMap" tabindex="0" width="1800" height="900" aria-label="Static orbital ground tracks. Use the event list to inspect points."></canvas>'+
  '<div id="mapInfo" aria-live="polite"></div><div id="mapNote"></div></div>'+
  '<div id="atlasSide"><input id="mapSearch" type="search" aria-label="Find map events" placeholder="Object ID or event">'+
  '<button id="mapReset" hidden></button><div id="mapList"></div></div></div>'+
  '<div class="split"><button id="mapSave">Save map PNG</button><button id="mapReview">Inspect results →</button></div>')
 const dialog=$('dialog'),canvas=$('runMap'),ctx=canvas.getContext('2d'),base=document.createElement('canvas')
 base.width=W;base.height=H
 let z=1,left=0,top=0
 backdrop(base,tracks,z,left,top)
 dialog.classList.add('atlasDialog')
 const title=root.demo?.title||root.config.preset?.title||root.config.target||'Simulation'
 $('atlasTitle').textContent=title+'  /  '+clock(a.duration)+'  /  '+a.coverage.length+' segments  /  '+stamp(a.epoch,0)
 $('mapNote').textContent='Ground tracks of playback objects. Bright lines follow impact participants and the initial reference. S starts the run. E marks one final position when available. '+(a.epoch==null?'Illustrative longitude without a UTC epoch. ':'')+'Crossing lines alone do not imply contact. Entry points are at 120 km, not landing sites.'
 const enabled=new Set(Object.keys(colors))
 let focus=null,group=null,selected=null,scale=2
 const list=$('mapList'),info=$('mapInfo')
 const priority={pass:0,entry:1,end:2,start:3,contact:4}
 const ordered=[...events].sort((a,b)=>priority[a.type]-priority[b.type])
 for(const [type,name] of Object.entries({start:'Start',contact:'Collisions',entry:'Entries',pass:'Passes',end:'End'})){
  const n=events.filter(e=>e.type===type).length
  if(!n)continue
  const b=document.createElement('button')
  b.style.setProperty('--key',colors[type])
  b.textContent=name+(type==='start'||type==='end'?'':' '+n)
  b.setAttribute('aria-pressed','true')
  b.onclick=()=>{
   if(enabled.has(type))enabled.delete(type);else enabled.add(type)
   b.setAttribute('aria-pressed',String(enabled.has(type)))
   reset()
  }
  $('mapKeys').append(b)
 }
 function dot(e){
  const [x,y]=e.xy
  const r=(e.tag?9:e.type==='pass'?2.5:4)*scale
  ctx.fillStyle=colors[e.type];ctx.strokeStyle='#02080d';ctx.lineWidth=scale
  ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fill();ctx.stroke()
  if(e.tag){
   ctx.fillStyle='#001018';ctx.textAlign='center';ctx.textBaseline='middle'
   ctx.font='bold '+11*scale+'px monospace';ctx.fillText(e.tag,x,y+.4*scale)
  }
 }
 function paint(){
  ctx.drawImage(base,0,0)
  ctx.save()
  ctx.setTransform(z,0,0,z,-left*z,-top*z)
  if(focus){
   ctx.lineWidth=2*scale;ctx.strokeStyle='#f1fcff'
   for(const id of focus.ids){
    const path=paths.get(id)
    if(path)for(const track of tracks)if(track.id===path.id)ctx.stroke(track.path)
   }
  }
  for(const e of ordered)if(enabled.has(e.type))dot(e)
  if(focus){
   if(focus.type)dot(focus)
   const [x,y]=focus.xy
   ctx.beginPath();ctx.arc(x,y,13*scale,0,Math.PI*2)
   ctx.lineWidth=1.6*scale;ctx.strokeStyle='#fff';ctx.stroke()
  }
  ctx.restore()
 }
 function inspect(e,nearby=0){
  focus=e
  info.replaceChildren()
  if(e){
   const [x,y]=e.xy
   const b=document.createElement('b')
   b.style.color=colors[e.type]||'#fff';b.textContent=e.title
   const when=e.t==null?'':'T+'+e.t.toFixed(3)+' s · '+stamp(a.epoch,e.t)+' · '
   info.append(b,document.createTextNode(e.detail+'\n'+when+(90-y*180/H).toFixed(2)+'° lat · '+(x*360/W-180).toFixed(2)+'° lon'+(nearby>1?' · '+nearby+' nearby, click to list':'')))
  }else info.textContent='Hover over a marker or path to inspect it. Select a crowded point to list nearby events. Use the legend to toggle layers.'
  paint()
 }
 function rows(){
  const q=$('mapSearch').value.trim().toLowerCase()
  const filtered=(group||events).filter(e=>enabled.has(e.type)&&(e.title+' '+e.detail).toLowerCase().includes(q))
  if(!group&&!q)filtered.sort((a,b)=>Number(!a.tag)-Number(!b.tag))
  list.replaceChildren()
  $('mapReset').hidden=!group
  $('mapReset').textContent='← All events · '+filtered.length+' nearby'
  const detailStart=filtered.find(e=>!e.tag)
  let n=0
  function more(){
   for(const e of filtered.slice(n,n+60)){
    if(!group&&!q&&(e===filtered[0]||e===detailStart)){
     const heading=document.createElement('h3')
     heading.textContent=e.tag?'Run milestones':'Approaches and entries'
     list.append(heading)
    }
    const b=document.createElement('button'),t=document.createElement('time')
    t.textContent=clock(e.t);t.style.color=colors[e.type]
    b.append(t,document.createTextNode(e.title))
    b.onmouseenter=b.onfocus=()=>inspect(e)
    b.onclick=()=>{
     selected=e
     if(z>1)setView(z,e.xy[0]-W/(2*z),e.xy[1]-H/(2*z))
     inspect(e)
    }
    list.append(b)
   }
   n+=60
   if(n<filtered.length){
    const b=document.createElement('button');b.textContent='More events ↓'
    b.onclick=()=>{b.remove();more()};list.append(b)
   }
  }
  more()
  if(!filtered.length)list.textContent='No matching events'
  list.scrollTop=0
 }
 function reset(){
  group=null;selected=null;$('mapSearch').value='';rows();inspect(null)
 }
 $('mapReset').onclick=reset
 $('mapSearch').oninput=rows
 list.onmouseleave=()=>inspect(selected)
 function locate(ev,click){
  const [sx,sy]=local(ev),x=left+sx/z,y=top+sy/z
  const near=ordered.filter(e=>enabled.has(e.type)&&Math.hypot(x-e.xy[0],y-e.xy[1])<=11*scale).reverse()
  const score=e=>Math.hypot(x-e.xy[0],y-e.xy[1])-(e.tag?6:0)*scale
  near.sort((a,b)=>score(a)-score(b)||priority[b.type]-priority[a.type])
  let e=near[0]
  if(!e){
   ctx.lineWidth=8*scale
   const r=tracks.findLast(r=>ctx.isPointInStroke(r.path,x,y))
   if(r)e={ids:[key(r.n,r.id)],title:'Ground track · '+r.body.id,detail:'Segment '+(r.n+1)+' · '+(r.body.catalogue?'SGP4':r.body.ephemeris?'Supplied samples':'Playback trajectory'),xy:[x,y]}
  }
  if(click){
   group=near.length?near:null;selected=e||null;$('mapSearch').value='';rows()
  }
  inspect(e||selected,near.length)
 }
 const clamp=(v,min,max)=>Math.max(min,Math.min(max,v))
 function local(e){
  const rect=canvas.getBoundingClientRect()
  return [(e.clientX-rect.left)*W/rect.width,(e.clientY-rect.top)*H/rect.height]
 }
 function setView(next,x,y){
  z=clamp(next,1,64)
  left=clamp(x,0,W-W/z);top=clamp(y,0,H-H/z)
  scale=Math.min(4,W/Math.max(1,canvas.clientWidth))/z
  $('mapZoom').textContent=Number(z.toFixed(2))+'×'
  $('mapMinus').disabled=z===1
  $('mapPlus').disabled=z===64
  canvas.style.cursor=z>1?'grab':'crosshair'
  backdrop(base,tracks,z,left,top)
  paint()
 }
 function zoom(factor,point){
  const [x,y]=point||[W/2,H/2]
  const next=clamp(z*factor,1,64)
  let u=left+x/z,v=top+y/z
  // Keep the same event under the pointer even if the wheel starts on its rim.
  if(point&&focus?.type&&Math.hypot(focus.xy[0]-u,focus.xy[1]-v)<=11*scale){
   u=focus.xy[0];v=focus.xy[1]
  }else if(!point&&selected&&factor>1){
   u=selected.xy[0];v=selected.xy[1]
  }
  setView(next,u-x/next,v-y/next)
 }
 $('mapPlus').onclick=()=>zoom(1.6)
 $('mapMinus').onclick=()=>zoom(1/1.6)
 $('mapFit').onclick=()=>setView(1,0,0)
 canvas.onwheel=e=>{
  e.preventDefault()
  const dy=e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?canvas.clientHeight:1)
  zoom(Math.exp(clamp(-dy*.002,-1,1)),local(e))
 }
 canvas.onkeydown=e=>{
  const steps={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowDown:[0,1],ArrowUp:[0,-1]}
  const delta=steps[e.key]
  if(delta)setView(z,left+delta[0]*W/(6*z),top+delta[1]*H/(6*z))
  else if(e.key==='+'||e.key==='=')zoom(1.6)
  else if(e.key==='-')zoom(1/1.6)
  else if(e.key==='0')setView(1,0,0)
  else return
  e.preventDefault()
 }
 const pointers=new Map()
 let moved=false,origin
 function gesture(){
  const [a,b]=pointers.values()
  if(!b)return [...a,0]
  return [(a[0]+b[0])/2,(a[1]+b[1])/2,Math.hypot(a[0]-b[0],a[1]-b[1])]
 }
 canvas.onpointerdown=e=>{
  if(e.button!==0)return
  canvas.setPointerCapture(e.pointerId)
  pointers.set(e.pointerId,local(e))
  moved=pointers.size>1
  origin=[e.clientX,e.clientY]
 }
 canvas.onpointermove=e=>{
  if(!pointers.has(e.pointerId)){
   if(e.pointerType==='mouse'&&!pointers.size)locate(e,false)
   return
  }
  if(!moved&&Math.hypot(e.clientX-origin[0],e.clientY-origin[1])<4)return
  moved=true
  const [x,y,d]=gesture()
  pointers.set(e.pointerId,local(e))
  const [u,v,r]=gesture(),next=d&&r?clamp(z*r/d,1,64):z
  if(next!==1||z!==1)setView(next,left+x/z-u/next,top+y/z-v/next)
 }
 canvas.onpointerup=e=>{
  if(pointers.delete(e.pointerId)&&!moved)locate(e,true)
 }
 canvas.onpointercancel=canvas.onlostpointercapture=e=>pointers.delete(e.pointerId)
 canvas.onpointerleave=()=>{if(!pointers.size)inspect(selected)}
 const resize=new ResizeObserver(()=>setView(z,left,top))
 setView(1,0,0)
 resize.observe(canvas)
 dialog.addEventListener('close',()=>{resize.disconnect();dialog.classList.remove('atlasDialog')},{once:true})
 $('mapReview').onclick=()=>{
  dialog.addEventListener('close',()=>$('review').click(),{once:true})
  dialog.close()
 }
 $('mapSave').onclick=()=>{
  const out=document.createElement('canvas')
  out.width=W;out.height=H+150
  const g=out.getContext('2d')
  g.fillStyle='#051015';g.fillRect(0,0,W,H+150)
  const saved=focus,old=scale
  focus=null;scale=2/z;paint();g.drawImage(canvas,0,82);focus=saved;scale=old;paint()
  g.font='bold 24px monospace';g.fillStyle='#a9edff'
  g.fillText('ODYSSEY   /   '+$('atlasTitle').textContent+'   /   '+$('mapZoom').textContent,24,50,W-48)
  g.font='20px monospace'
  g.fillText([...$('mapKeys').children].filter(b=>b.getAttribute('aria-pressed')==='true').map(b=>b.textContent).join('   /   ')+'   ·   Simulated ground tracks · '+(a.epoch==null?'illustrative longitude · ':'')+'entries at 120 km',24,H+124,W-48)
  const link=document.createElement('a');link.download='odyssey-full-run.png';link.href=out.toDataURL();link.click()
 }
 reset()
}
