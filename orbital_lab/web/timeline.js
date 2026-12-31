// Derive the journal from playback time, including events skipped at high speed.
const el=id=>document.getElementById(id)
const marks=el('marks'),tip=el('passTip'),toggle=el('logToggle'),list=el('eventLog')
const elapsed=t=>'T+'+t.toFixed(3)+' s'
const distance=x=>x<1?(1000*x).toFixed(2)+' m':x.toFixed(3)+' km'
const label=o=>o.name?o.id+' · '+o.name:o.id
const pair=(d,h)=>label(d.objects[h.j])+' ↔ '+label(d.objects[h.i])
const contact=(d,h)=>d.next&&Math.abs(h.t-d.duration)<.0001&&[h.i,h.j].every(i=>d.next.event.parents.includes(d.objects[i].id))
const detail=h=>distance(h.km)+' · '+h.speed.toFixed(3)+' km/s relative'+(h.edge?' · window edge':'')
const utc=(epoch,t)=>epoch==null?'':new Date((epoch+t)*1000).toISOString().replace('T',' ').replace('Z',' UTC')
let scene,events=[],shown=-1,select,epoch,offset=0,active
let hideTimer
const deferClose=()=>{clearTimeout(hideTimer);hideTimer=setTimeout(closeTip,220)}
tip.onmouseenter=()=>clearTimeout(hideTimer)
tip.onmouseleave=deferClose
function closeTip(){
 clearTimeout(hideTimer)
 tip.hidden=true
 if(active)active.removeAttribute('aria-describedby')
 active=null
}
function setLog(open){
 list.hidden=!open
 toggle.setAttribute('aria-expanded',String(open))
 if(open){renderLog();list.scrollTop=0}
}
toggle.onclick=()=>setLog(list.hidden)
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'){closeTip();setLog(false)}
})
function markers(){
 closeTip()
 marks.replaceChildren()
 if(!scene?.duration||!scene.hits.length)return
 const groups=[]
 const width=marks.clientWidth
 for(const h of scene.hits.slice(0,30).sort((a,b)=>a.t-b.t)){
  const x=width*h.t/scene.duration
  const last=groups.at(-1)
  if(last&&x-last.x<22)last.items.push(h)
  else groups.push({x,items:[h]})
 }
 for(const {x,items} of groups){
  const b=document.createElement('button')
  b.type='button'
  b.style.left=x+'px'
  b.classList.toggle('cluster',items.length>1)
  if(items.length>1)b.textContent=items.length
  const descriptions=items.map(h=>pair(scene,h)+' · '+elapsed(h.t)+' · '+detail(h))
  b.setAttribute('aria-label',(items.length>1?items.length+' grouped passes':'Closest approach')+' · '+descriptions.join(' / '))
  let index=0
  function show(){
   closeTip()
   active=b
   const grouped=items.length>1
   tip.classList.toggle('grouped',grouped)
   tip.replaceChildren()
   const kind=h=>contact(scene,h)?'Simulated contact':h.edge?'Window minimum':'Closest approach'
   function add(parent,tag,text){
    if(!text)return
    const node=document.createElement(tag)
    node.textContent=text
    parent.append(node)
   }
   add(tip,'strong',grouped?items.length+' passes grouped on timeline':kind(items[0]))
   if(grouped)add(tip,'small','Select the marker repeatedly to visit each pass')
   items.forEach((h,i)=>{
    const row=document.createElement('div')
    if(grouped)row.className='passItem'+(i===index?' current':'')
    add(row,'b',(grouped?(i+1)+'. '+kind(h)+' · ':'')+pair(scene,h))
    add(row,'div',elapsed(h.t)+' · '+detail(h))
    add(row,'small',utc(epoch,offset+h.t))
    tip.append(row)
   })
   if(!grouped)add(tip,'small','Select to inspect pass')
   tip.hidden=false
   tip.scrollTop=0
   const current=tip.querySelector('.current')
   if(current&&current.offsetTop+current.offsetHeight>tip.clientHeight)tip.scrollTop=current.offsetTop-10
   tip.style.left=Math.max(0,Math.min(x+7-tip.offsetWidth/2,marks.parentElement.clientWidth-tip.offsetWidth))+'px'
   b.setAttribute('aria-describedby','passTip')
  }
  b.onmouseenter=b.onfocus=show
  b.onmouseleave=()=>{if(active===b)deferClose()}
  b.onblur=()=>{if(active===b)closeTip()}
  b.onclick=()=>{
   show()
   select(items[index])
   index=(index+1)%items.length
  }
  marks.append(b)
 }
}
new ResizeObserver(markers).observe(marks)

function collect(d,start,depth,assessment){
 const add=(at,text,kind='')=>events.push({at:start+at,text,kind})
 const e=d.event,c=d.config
 if(d.live){
  add(0,(d.replay?'Catalogue replay':d.backup?'Backup catalogue':'Catalogue view')+' · '+d.objects.length.toLocaleString()+' objects · SGP4')
  return
 }
 if(d.forecast){add(0,d.forecast.comparison?'Model comparison started':'Day 9 forecast started');return}
 if(e?.parents){
  add(0,'Simulated contact '+e.generation+' · '+e.parents.join(' + ')+' · '+(e.collision.relative_m_s/1000).toFixed(3)+' km/s','contact')
 }else if(e){
  const action={update:'Trajectory replaced',add:'Object added',incoming:'Incoming object',directed:'Directional release',detach:'Component detached',breakup:'Breakup',collision:'Forced collision'}
  add(0,(action[e.operation||c.kind]||'Scenario started')+' · '+c.target)
 }else add(0,(c.preset?.title||({tracked:'Tracked cloud',fleet:'Satellite simulation',synthetic:'Synthetic breakup',encounter:'Encounter study'})[c.mode]||'Simulation')+' · '+d.objects.length+' objects')
 if(d.release&&!e?.operation&&c.kind!=='incoming'&&c.kind!=='detach'){
  add(0,'Cloud released · '+(d.release.law?.resolved??d.objects.length)+' sampled fragments')
 }
 const coverage=assessment?.coverage[depth]
 if(coverage?.eligible!=null)add(0,'Catalogue screen · '+(coverage.eligible-coverage.unavailable).toLocaleString()+' trajectories · '+coverage.partial+' partial')
 for(const h of d.hits){
  if(contact(d,h))continue
  add(h.t,(h.edge?'Window minimum':'Closest approach')+' · '+pair(d,h)+' · '+detail(h),'pass')
 }
 for(const h of assessment?.encounters||[]){
  if(h.segment===depth&&h.catalogue&&!d.objects.some(o=>o.id===h.other))
   add(h.t,'Catalogue pass · '+h.source+' ↔ '+h.other+' · '+detail(h),'pass')
 }
 const entries=assessment?.entries.filter(r=>r.segment===depth)||[]
 for(const r of entries)add(r.t,r.id+' · descending through 120 km','entry')
 for(const o of d.objects)if(o.exit_s!=null&&!entries.some(r=>r.id===o.id))
  add(o.exit_s,o.id+' · trajectory unavailable')
 if(d.halt)add(d.duration,d.halt,'contact')
 else if(!d.next)add(d.duration,'End of simulation window')
}

export function timeline(d,root,depth,jump){
 scene=d;select=jump;events=[];shown=-1;offset=0
 const assessment=d.forecast?null:root?.assessment
 epoch=assessment?.epoch??(d.epoch?Date.parse(d.epoch)/1000:d.live?d.config.epoch:null)
 if(!d.forecast&&!d.live){
  let prior=root
  for(let n=0;n<depth&&prior&&prior!==d;n++){
   collect(prior,offset,n,assessment)
   offset+=prior.duration
   prior=prior.next
  }
 }
 collect(d,offset,depth,assessment)
 events.sort((a,b)=>a.at-b.at)
 markers()
}
export function syncLog(t){
 const now=offset+t
 let lo=0,hi=events.length
 while(lo<hi){
  const mid=(lo+hi)>>1
  if(events[mid].at<=now+1e-7)lo=mid+1
  else hi=mid
 }
 if(lo===shown)return
 shown=lo
 el('logCount').textContent=lo
 el('logLatest').textContent=events[lo-1]?.text||''
 if(!list.hidden)renderLog()
}
function renderLog(){
 const lo=shown
 const previous=list.scrollTop,oldHeight=list.scrollHeight
 list.replaceChildren()
 for(let i=lo-1;i>=Math.max(0,lo-200);i--){
  const e=events[i],row=document.createElement('li'),time=document.createElement('time')
  row.className=e.kind
  time.textContent=elapsed(e.at)
  time.title=utc(epoch,e.at)
  row.append(time,document.createTextNode(e.text))
  list.append(row)
 }
 if(lo>200){
  const note=document.createElement('li')
  note.textContent='Latest 200 events · rewind to see earlier activity'
  list.append(note)
 }
 if(previous>0)list.scrollTop=previous+list.scrollHeight-oldHeight
}
