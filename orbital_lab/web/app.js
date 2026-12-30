import {state,render,orient,reset} from './globe.js'
import {showExposure,planeFor,exportStudy} from './exposure.js'
import {windowAt,choices,partners,traces,separation} from './live.js'
const $=id=>document.getElementById(id)
const intro=$('intro')
intro.onclick=()=>intro.remove()
intro.onanimationend=e=>{if(e.target===intro)intro.remove()}
if(matchMedia('(prefers-reduced-motion: reduce)').matches)intro.remove()
try{
 if(sessionStorage.odyssey)intro.remove()
 sessionStorage.odyssey='seen'
}catch{ /* Storage is optional. */ }
let following=false
function follow(on){
 following=on
 $('follow').classList.toggle('on',on)
 $('follow').setAttribute('aria-pressed',on)
}
$('follow').onclick=()=>{follow(!following);draw()}
$('next').onclick=()=>{if(data){
 if(data.live){const list=[...data.visible];if(list.length)selectLive(list[(list.indexOf(pick)+1)%list.length]);return}
 $('pick').value=(pick+1)%data.objects.length;$('pick').onchange()
}}
$('globe').addEventListener('pointerdown',()=>follow(false))
$('home').addEventListener('click',()=>follow(false))
function fill(range){
 range.style.setProperty('--fill',100*(+range.value-range.min)/(range.max-range.min)+'%')
}
const parents={cosmos1408:'Cosmos-1408',fengyun:'Fengyun-1C',iridium:'Iridium 33',cosmos2251:'Cosmos-2251'}
const models={shared:'Shared Neural ODE',regression:'Matched regression',least_squares:'Fitted physics',sgp4:'SGP4'}
const colors=['#7fe3ff','#a59bfe','#73adff','#ffbc76']
const names={tracked:'Tracked cloud',synthetic:'Synthetic breakup',encounter:'Controlled crossing'}
const short=['Neural ODE','Regression','Physics','SGP4']
const fmt=(n,d=1)=>n==null?'—':n.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d})
const km=x=>x<1?fmt(x*1000,2)+' m':fmt(x,2)+' km'
const clock=t=>[Math.floor(t/3600),Math.floor(t/60)%60,Math.floor(t)%60].map(x=>String(x).padStart(2,'0')).join(':')
const pair=(a,b)=>'<div class="split">'+a+b+'</div>'
const line=(k,v,cls='')=>'<div class="line"><span>'+k+'</span><strong class="'+cls+'">'+v+'</strong></div>'
const note=s=>'<p class="note">'+s+'</p>'
const stat=(v,k)=>'<div class="stat"><b>'+v+'</b><small>'+k+'</small></div>'
const opt=(v,k)=>'<option value="'+v+'">'+k+'</option>'
const select=(id,label,choices)=>'<div><label for="'+id+'">'+label+'</label><select name="'+id+'" id="'+id+'">'+Object.entries(choices).map(([v,k])=>opt(v,k)).join('')+'</select></div>'
const num=(id,label,x,min,max,step=1)=>'<div><label for="'+id+'">'+label+'</label><input required type="number" name="'+id+'" id="'+id+'" step="'+step+'" min="'+min+'" max="'+max+'" value="'+x+'"></div>'
const form=$('settings')
let data=null,mode='fleet',t=0,pick=0,hit=null,playing=false,tab='',last=0,saved={},busy=false
let prior=null,root=null,depth=0,returnPoint=null
let synced=false,rolling=false,prefetch=null,filterTimer
function selectLive(preferred,move=true){
 const d=data
 if(!d?.live)return
 const i=choices(d,preferred)
 $('sceneName').textContent=i==null?'No matching satellites':d.objects[i].name
 $('stamp').textContent='SGP4 · '+d.objects.length.toLocaleString()+' active records'
 if(i!=null){
  pick=i
  if(move)orient(d,i,t)
  partners(d,t,i)
  traces(d,i,()=>{if(data===d)draw()})
 }else $('partner').replaceChildren()
 draw()
}
function showLive(d,at,speed='1×',target='25544',move=true){
 data=root=d;mode='live';prior=null;depth=0;tab='';hit=null;prefetch=null
 pick=d.ids.get(target)??0
 t=Math.min(d.duration,Math.max(0,at-d.config.epoch))
 $('liveTools').hidden=$('liveActions').hidden=false
 for(const id of ['after','continuation','learned'])$(id).hidden=true
 $('tabs').parentElement.hidden=$('modes').parentElement.hidden=true
 $('earthMode').classList.add('on');$('fleetMode').classList.remove('on')
 $('now').hidden=false
 $('contact').innerHTML=''
 $('time').max=d.duration;$('marks').innerHTML='';$('tend').textContent=''
 $('frame').textContent='TEME / ESTIMATED · NOT TELEMETRY'
 $('legend').innerHTML='<span><i></i>Selected</span><span>GP · SGP4</span>'
 $('speed').value=speed
 for(const o of $('speed').options)o.disabled=parseInt(o.value)>60
 $('export').textContent='Export selection'
 selectLive(d.ids.get(target),move)
 message('')
}
async function openLive(){
 if(busy)return
 const old=playing
 busy=true;play(false)
 message('Loading active satellite orbits…')
 try{
  const d=await windowAt()
  if(!data?.live){$('lookup').value='';$('group').value='all';follow(false);reset()}
  synced=true
  showLive(d,Date.now()/1000,'1×',data?.live?data.objects[pick].id:'25544')
  play(true)
 }catch(e){message('Live Earth unavailable · '+e.message);play(old)}
 finally{busy=false}
}
$('earthMode').onclick=openLive
$('now').onclick=openLive
$('fleetMode').onclick=()=>{
 if(busy)return
 if(data?.live||data?.event||mode!=='fleet'){
  mode='fleet';document.querySelectorAll('#modes button').forEach(b=>b.classList.toggle('on',b.dataset.mode==='fleet'))
  controls();run()
 }
}
$('lookup').oninput=()=>{clearTimeout(filterTimer);filterTimer=setTimeout(()=>selectLive(pick),150)}
$('group').onchange=()=>{$('lookup').value='';selectLive(pick)}
$('partner').onchange=()=>draw()
$('partner').onpointerdown=()=>{if(data?.live)partners(data,t,pick,$('partner').value)}
async function roll(d){
 if(rolling||busy||!playing)return
 rolling=true
 try{
  const next=await prefetch
  if(data!==d||!playing||busy)return
  if(!next)throw Error('Window unavailable')
  const id=d.objects[pick].id,oldPartner=$('partner').value
  showLive(next,synced?Date.now()/1000:d.config.epoch+t,$('speed').value,id,false)
  if(oldPartner&&next.visible.has(pick)&&next.objects[pick].id===id)partners(next,t,pick,oldPartner)
 }catch(e){play(false);message('Playback paused · use Now to reload the catalogue')}
 finally{rolling=false}
}
const fields=$('eventInputs')
fields.innerHTML=pair(num('pieces','Fragment cap',64,8,96),num('targetMass','Target mass · kg',1000,50,50000))+
 pair(num('impactor','Impactor · kg',10,.01,5000,'any'),num('angle','Velocity angle · °',45,.1,180,'any'))+
 '<details><summary>Release & screening settings</summary>'+
 select('yieldMode','Yield',{model:'Model estimate',fixed:'Fixed sample'})+
 num('explosionScale','Explosion scale S',1,.1,1,.01)+
 pair(num('budget','Energy cap · J',200000,1,10000000),num('eventSeed','Seed',7,0,999999))+
 pair(num('eventHours','Window · h',3,1,24),num('eventScreen','Screen · km',2,.01,150,'any'))+
 num('eventDensity','Atmospheric density multiplier',1,.1,10,'any')+'</details>'
fields.onsubmit=e=>e.preventDefault()
function eventSettings(kind){
 const value=id=>$(id).valueAsNumber
 const source=data.live?{...data.config,auto:$('liveAuto').checked,mass:value('assumeM'),radius:value('assumeR')}:data.config
 const partner=data.live&&kind==='collision'?$('partner').value:''
 return {mode:'event',source,target:data.objects[pick].id,at:t,kind,...(partner?{partner}:{}),
  count:value('pieces'),mass:value('targetMass'),impactor:value('impactor'),angle:value('angle'),
  yield_mode:$('yieldMode').value,explosion_scale:value('explosionScale'),
  energy:value('budget'),seed:value('eventSeed'),hours:value('eventHours'),
  threshold:value('eventScreen'),density:value('eventDensity')}
}
$('break').onclick=()=>run('breakup')
$('collide').onclick=()=>run('collision')
$('replay').onclick=()=>{if(!busy){t=0;pick=0;hit=null;$('pick').value='0';orient(data,pick,t);panel('Evolution');draw();play(true)}}
$('undo').onclick=()=>{
 if(!prior||busy)return
 play(false)
 const old=prior;prior=null
 if(old.data.live){
  synced=false;follow(old.following)
  showLive(old.data,old.data.config.epoch+old.t,old.speed,old.data.objects[old.pick].id)
  if(old.partner){partners(data,t,pick,old.partner);draw()}
  return
 }
 root=old.data;depth=0;display(old.data,old)
}
function controls(){
 const count=pair(num('count','Fragments',64,8,96),num('seed','Seed',7,0,999999))
 const window=pair(num('hours','Window · h',3,1,24),num('threshold','Screen · km',mode==='tracked'?25:2,.01,150,'any'))
 if(mode==='fleet'){
  form.innerHTML=select('geometry','Fleet layout',{random:'Seeded fleet',crossing:'Test crossing',miss:'50 m near miss',cascade:'Two-stage test'})+
   select('auto','Physical contacts',{true:'Auto-resolve',false:'Screen only'})+
   pair(num('count','Satellites',48,8,96),num('seed','Seed',7,0,999999))+window+
   '<details><summary>Automatic contact assumptions</summary>'+
   pair(num('radius','Radius each · m',.5,.01,10,'any'),num('mass','Mass each · kg',1000,50,50000))+
   pair(num('limit','Fragment cap',48,8,96),num('energy','Energy cap · J',200000,1,10000000))+'</details>'
 }else if(mode==='tracked'){
  form.innerHTML=select('parent','Development population',parents)+select('model','Propagator',models)+count+
  num('day','Start day after issue',0,0,180)+window
 }else if(mode==='synthetic'){
  form.innerHTML=select('calibration','Dispersion target',{none:'Collision prior',...parents,
   'transfer:cosmos1408':'Transfer · omit Cosmos-1408','transfer:fengyun':'Transfer · omit Fengyun','transfer:both2009':'Transfer · omit 2009 pair'})+count+
  pair(num('altitude','Altitude · km',450,300,900),num('mass','Mass · kg',1000,50,50000))+
  num('energy','Ejection energy limit · J',30000,1,10000000)+num('density','Density multiplier',1,.1,10,'any')+window
 }else{
  form.innerHTML=select('edge','Encounter geometry',{false:'Interior crossing',true:'Window edge'})+
    num('radius','Combined radius · m',.5,.01,100,'any')+num('scale','Uncertainty scale',1,.1,10,'any')+
    num('correlation','Cross-object correlation',0,-.95,.95,'any')+num('seed','Monte Carlo seed',505,0,999999)
 }
 for(const [k,v] of Object.entries(saved[mode]||{}))if(form.elements[k])form.elements[k].value=v??'none'
 for(const input of form.querySelectorAll('input[type=number]:not(#seed)')){
  const range=document.createElement('input')
  range.type='range';range.min=input.min;range.max=input.max
  range.step=input.step==='any'?'.01':input.step
  range.setAttribute('aria-label',input.labels[0].textContent+' slider')
  const sync=()=>{range.value=input.value;fill(range)}
  range.oninput=()=>{input.value=range.value;fill(range)}
  input.oninput=sync;input.after(range);sync()
 }
 $('extra').innerHTML=mode==='synthetic'?'<button id="recon">Reconstruction lab ↗</button>':mode==='fleet'?'<button id="cascade">Play two-stage collision test</button>':''
 if($('cascade'))$('cascade').onclick=()=>{
  form.reset();$('geometry').value='cascade';$('auto').value='true';$('hours').value=1
  for(const input of form.querySelectorAll('input[type=number]'))input.oninput?.()
  run()
 }
 if($('recon'))$('recon').onclick=reconstruction
 $('caveat').innerHTML={
  fleet:'Simulated satellites · A/m 0.01 m²/kg. The two-stage test aims a third satellite at a fragment. Only overlapping hard bodies trigger impacts. Up to four contacts per run.',
  tracked:'Synchronized day-120 histories. Random sample without replacement. Positions are catalogue forecasts. No calibrated collision probabilities.',
  synthetic:'Co-located release · 53° inclination. J2 and rotating drag with a fixed MSIS profile. Screening starts at +10 min. Transfer applies a speed factor derived from the other two events. Parent names alone select legacy spread fits.',
  encounter:'Two simulated objects. Joint covariance and radius are assumptions. Each run draws 32,768 trajectories. No operational collision warnings.'
 }[mode]
}
function config(){
 const c={mode}
 for(const el of form.elements)if(el.name)c[el.name]=el.type==='number'?el.valueAsNumber:el.value
 if(c.calibration==='none')c.calibration=null
 if('edge' in c)c.edge=c.edge==='true'
 if('auto' in c)c.auto=c.auto==='true'
 return c
}
function message(s){$('status').textContent=s;$('status').style.display=s?'block':'none'}
async function api(path,c){
 const res=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(c)})
 const v=await res.json()
 if(!res.ok)throw Error(v.error||'Request failed')
 return v
}
function play(on){
 playing=on;last=performance.now()
 $('play').classList.toggle('playing',on)
 $('play').title=on?'Pause':'Play'
 $('play').setAttribute('aria-label',$('play').title)
 if(!on&&data?.live)synced=false
}
async function run(kind=null){
 if(busy)return
 if(kind){
  if(!data||!['live','fleet','tracked'].includes(data.config.mode))return
  if(data.live&&!data.visible.has(pick))return
  if(data.live&&(!$('assumeM').checkValidity()||!$('assumeR').checkValidity())){
   $('liveActions').querySelector('details').open=true
   $('assumeM').reportValidity();$('assumeR').reportValidity();return
  }
  if(!fields.checkValidity()){fields.querySelector('details').open=true;fields.reportValidity();return}
 }else if(!form.reportValidity())return
 play(false);busy=true
 const c=kind?eventSettings(kind):config()
 const old={data,pick,t,hit,tab,speed:$('speed').value,following,partner:$('partner').value}
 const locks=document.querySelectorAll('aside button,aside input,aside select,#time,#play,#rewind')
 locks.forEach(b=>b.disabled=true)
 message(kind?'Propagating '+kind+' on '+c.target+'…':'Propagating trajectories and refining close approaches…')
 try{
  const next=await api('/run',c)
  prior=kind?old:null
  root=next;depth=0
  if(!kind)saved[mode]=c
  display(next)
 }catch(e){message(e.message+' · Display unchanged.')}
 finally{busy=false;locks.forEach(b=>b.disabled=false)}
}
function display(next,restore=null){
  data=next;pick=restore?.pick??0;hit=restore?.hit??null
  prefetch=null;synced=false
  $('liveTools').hidden=$('liveActions').hidden=$('now').hidden=true
  $('earthMode').classList.remove('on');$('fleetMode').classList.toggle('on',data.config.mode==='fleet')
  $('export').textContent='Export JSON'
  for(const o of $('speed').options)o.disabled=false
  const c=data.config,mode=c.mode
  const resolved=data.release?.law?.resolved??c.count
  $('continuation').hidden=!data.forecast
  $('modes').parentElement.hidden=!!data.forecast||data.config.source?.mode==='live'
  $('tabs').parentElement.hidden=!!data.forecast
  reset();follow(false)
  t=restore?.t??(mode==='encounter'?data.risk.tca_s:mode==='synthetic'?Math.min(3600,data.duration*.5):mode==='tracked'?Math.min(1800,data.duration*.25):0)
  if(mode==='encounter')hit=data.hits[0]
  orient(data,pick,t)
  $('source').textContent=mode==='tracked'?(data.artificial?'ARTIFICIAL  /  DAY ':'DEVELOPMENT  /  DAY ')+c.day:'CONTROLLED  /  '+(mode==='synthetic'?'RELEASE':'TWO BODY')
  if(data.artificial)$('caveat').textContent='Artificial tracking histories. Population selects a training fold and the archived comparison. Orbits and passes are simulated.'
  $('sceneName').textContent=mode==='tracked'?parents[c.parent]:names[mode]
  $('stamp').textContent=mode==='tracked'?models[c.model]+'  ·  '+data.objects.length+' of '+data.cohort:mode==='synthetic'?c.count+' fragments  ·  '+c.altitude+' km':(c.edge?'Boundary':'Interior')+'  ·  240 seconds'
  $('after').hidden=!data.event
  $('contact').innerHTML=data.next?line('Contact in segment',fmt(data.duration,3)+' s','warn')+
    '<button class="wide" id="toContact">Jump to contact</button>':data.halt?note(data.halt):''
  if($('toContact'))$('toContact').onclick=()=>advanceContact()
  $('undo').textContent=depth?'Restore initial scene':'Restore parent'
  $('trigger').hidden=!['tracked','fleet'].includes(mode)
  for(const el of [form,$('run'),$('extra'),$('caveat')])el.hidden=!!data.event
  if(mode==='fleet'){
   $('targetMass').value=c.mass
   $('source').textContent='CONTROLLED  /  SATELLITES'
   $('sceneName').textContent=$('geometry').selectedOptions[0].textContent
   $('stamp').textContent=c.count+' satellites · J2 + drag · '+(c.auto?'Auto contacts':'Screen only')
  }
  if(data.event){
   const e=data.event,b=data.release
   $('source').textContent='SIMULATED  /  '+c.kind.toUpperCase()
   $('sceneName').textContent=c.target+' · '+resolved+' fragments'
   $('stamp').textContent='Released at '+clock(c.at)+' · J2 + drag'
   $('eventInfo').innerHTML=line(c.kind==='collision'?'Collision':'Breakup',c.target)+
    (e.generation?line('Automatic contact '+e.generation,fmt(e.contact_m,3)+' m'):'')+
    line('Regime',b.law.regime)+line('Expected · 11 cm–2 m',fmt(b.law.unconstrained??b.law.expected,1))+
    line('Simulated sample',resolved+' / cap '+b.law.limit)+
    line('Parent model',e.source_mode==='live'?'SGP4 / scenario':c.source.mode==='tracked'?models[c.source.model]:'J2 + drag')+
    (e.collision?line('Relative velocity',fmt(e.collision.relative_m_s/1000,3)+' km/s')+
     line('Center velocity change',fmt(Math.hypot(...e.center_si.slice(3).map((v,j)=>v-e.parent_si[j+3])),2)+' m/s'):'')+
    line('Ejection energy',fmt(b.kinetic_J/1000,2)+' kJ')+
    line('RMS kick',fmt(b.rms_m_s,2)+' m/s')+'<div id="spread"></div>'
   if(e.source_mode==='live'){
    $('source').textContent='HYPOTHETICAL / '+c.kind.toUpperCase()
    $('undo').textContent='Return to snapshot'
    if(e.subject)$('sceneName').textContent=e.subject.name+' · '+resolved+' fragments'
    if(e.utc)$('stamp').textContent=e.utc.slice(0,19).replace('T',' ')+' UTC'
    if(e.collision?.partner)$('eventInfo').innerHTML+=line('Forced partner',e.collision.partner.name)+line('Estimated separation at start',km(e.collision.original_distance_km))
    if(e.catalogue){
     const n=e.catalogue
     $('eventInfo').innerHTML+=line('Screened neighbors',n.eligible-n.unavailable)+line('In screen / displayed',n.within+' / '+n.shown)+note('Only displayed neighbors participate in subsequent hypothetical impacts. Masses and radii are assumed.')
    }
   }
  }
  $('frame').textContent=data.frame+'   /   '+data.step+' s samples   /   km · km/s'
  $('legend').innerHTML='<span><i></i>Selection</span><span><i style="background:'+(data.release?'#ff996e':'#ffffff')+'"></i>Object</span><span><i style="background:#ff7a45"></i>Pair</span>'
  if(data.event)$('legend').innerHTML='<span><i></i>Selected</span><span><i style="background:white"></i>Other</span><span><i style="background:#ff996e"></i>Debris</span>'
  $('pick').innerHTML=data.objects.map((o,i)=>opt(i,(mode==='tracked'&&!data.artificial?'NORAD ':'')+o.id+(o.name?' · '+o.name:''))).join('')
  $('time').max=data.duration;$('tend').textContent=clock(data.duration)
  $('pick').value=pick
  $('speed').value=restore?.speed??(mode==='encounter'||(data.event&&prior?.speed==='1×')?'1×':mode==='fleet'&&!data.next?'10×':'60×')
  $('marks').innerHTML=data.hits.slice(0,30).map(x=>'<span style="left:'+100*x.t/data.duration+'%"></span>').join('')
  if(data.forecast){
   $('source').textContent='EXPERIMENTAL  /  DAY 9'
   $('sceneName').textContent=data.forecast.id+' · five forecasts'
   $('stamp').textContent=Object.values(data.forecast.clipped_features).some(Boolean)?'Extrapolation · clipped model inputs':'Eight synthetic daily fits · one held-out day'
   $('legend').textContent='Cyan · selected model   /   White · comparisons'
   tab='';follow(true);draw();play(true);return
  }
  const tabs=mode==='tracked'?['Evolution','Exposure','Passes','Models']:data.release?['Evolution','Passes','Release']:mode==='fleet'?['Evolution','Passes']:['Risk','Passes','Inputs']
  $('tabs').innerHTML=tabs.map(s=>'<button>'+s+'</button>').join('')
  $('tabs').querySelectorAll('button').forEach(b=>b.onclick=()=>panel(b.textContent))
  panel(restore?.tab||tabs[0]);draw();message('')
  if(data.event){
   follow(true)
   $('sky').scrollIntoView({block:'nearest'})
  }
  if(!restore&&(data.event||mode==='fleet'))play(true)
  if(!restore&&data.next)$('sky').scrollIntoView({block:'nearest'})
  $('run').innerHTML='Run simulation <span>→</span>'
}
function draw(){
 if(!data)return
 const d=data,c=d.config,o=d.objects[pick],s=state(d,t,pick)
 $('time').value=t;fill($('time'));$('clock').textContent=clock(t)
 $('duration').textContent=d.epoch?new Date(Date.parse(d.epoch)+1000*t).toISOString().slice(0,19).replace('T',' ')+' UTC':'T + '+fmt(t,2)+' s'
 const active=d.live?d.visible.size:d.objects.filter((_,i)=>state(d,t,i)).length
 if(d.event){
  const count=d.release.law.resolved
  const cloud=Array.from({length:count},(_,i)=>state(d,t,i)).filter(Boolean)
  const mean=[0,1,2].map(k=>cloud.reduce((s,p)=>s+p[k],0)/cloud.length)
  const spread=Math.sqrt(cloud.reduce((s,p)=>s+mean.reduce((r,x,k)=>r+(x-p[k])**2,0),0)/cloud.length)
  $('spread').innerHTML=line('Active fragments',cloud.length+' / '+count)+line('RMS spread',cloud.length?km(spread):'—','good')
 }
 $('topstats').innerHTML=d.risk?stat(fmt(d.risk.miss_m,2),'Miss · m')+stat(fmt(d.risk.tca_s,2),'TCA · s'):
  stat(active,'Active')+stat(d.objects.length-active,'Exited')+stat(d.hits.length,'Pairs ≤ '+c.threshold+' km')
 const height=s?Math.hypot(...s.slice(0,3))-(c.mode==='tracked'?6378.135:6378.137):null
 let html=s?line('Altitude',fmt(height,2)+' km')+line('Speed',fmt(Math.hypot(...s.slice(3)),3)+' km/s'):note('Outside propagation domain')
 if(s){
  // Instantaneous two-body elements from the interpolated inertial state (km and s).
  const [x,y,z,u,v,w]=s,mu=c.mode==='tracked'?398600.8:398600.4418
  const r=Math.hypot(x,y,z),h=Math.hypot(y*w-z*v,z*u-x*w,x*v-y*u)
  const energy=(u*u+v*v+w*w)/2-mu/r,a=-mu/(2*energy)
  const ecc=Math.sqrt(Math.max(0,1+2*energy*h*h/(mu*mu)))
  const inc=Math.acos(Math.max(-1,Math.min(1,(x*v-y*u)/h)))*180/Math.PI
  html+=line('Inclination',fmt(inc,3)+'°')+line('Eccentricity',fmt(ecc,6))+
   line('Period',a>0?fmt(2*Math.PI*Math.sqrt(a**3/mu)/60,2)+' min':'Unbound')
  $('calc').innerHTML=line('Radial speed',fmt((x*u+y*v+z*w)/r,4)+' km/s')+
   line('Specific energy',fmt(energy,4)+' km²/s²')+line('Gravity · μ/r²',fmt(mu*1000/r**2,4)+' m/s²')
 }else $('calc').textContent='No valid state at this time.'
 if(d.live){
  const utc=c.epoch+t,age=(utc-o.epoch)/3600
  const instant=new Date(utc*1000).toISOString()
  $('source').textContent=synced&&playing?'LIVE EARTH / UTC':'LIVE EARTH / '+(playing?'SIMULATED TIME':'PAUSED')
  $('duration').textContent=instant.slice(0,10)+' UTC'
  $('clock').textContent=instant.slice(11,19)
  $('topstats').innerHTML=stat(active.toLocaleString(),'Matching')+stat(d.objects.length.toLocaleString(),'Active catalogue')
  html=line('NORAD',o.id)+line('Element epoch · UTC',new Date(o.epoch*1000).toISOString().slice(0,16).replace('T',' '))+
   line(age<0?'Ahead of clock':'Element age',fmt(Math.abs(age),1)+' h',Math.abs(age)>48?'warn':'')+html
  const partner=$('partner').value
  $('angle').parentElement.hidden=!!partner
  $('separation').textContent=partner?'Forced co-location at the target. Current estimated distance '+km(separation(d,t,pick,d.ids.get(partner)))+'. Uses the partner velocity and assumed mass.':'Select a nearby satellite to simulate a forced impact. Distances are estimates.'
  if(!active){html=note('Change the filter or search term.');$('calc').textContent='—'}
 }else $('angle').parentElement.hidden=false
 if(c.mode==='tracked')html+=line('Last fix before issue',fmt(o.age_s/3600,1)+' h')
 if(o.catalogue)html+=line('Object',o.name)+line('Neighbor model','SGP4')
 if(o.kick!=null)html+=line('Mass / A:m',fmt(o.mass,3)+' kg · '+fmt(o.area,3)+' m²/kg')+line('Impulse speed',fmt(o.kick)+' m/s')
 else if(o.area!=null)html+=line('Area / mass',fmt(o.area,3)+' m²/kg')
 if(o.exit_s!=null)html+=line('First invalid sample',clock(o.exit_s),'warn')
 if(hit){
  const a=state(d,t,hit.i),b=state(d,t,hit.j)
  if(a&&b)html+=line('Pair separation',km(Math.hypot(...a.slice(0,3).map((v,j)=>v-b[j]))),'warn')
 }
 $('state').innerHTML=html
 if(d.forecast){
  const ref=state(d,t,4),diff=Math.hypot(...s.slice(0,3).map((x,i)=>x-ref[i]))
  $('deviation').innerHTML=line('Separation',km(diff),'good')
  $('topstats').innerHTML=stat('Day 9','Forecast')+stat(km(diff),'Separation')
 }
 $('learned').hidden=o.kick==null||pick>=(d.packet??c.count)
 if(following)orient(data,pick,t)
 render(data,t,pick,hit,tab==='Exposure'?planeFor(data):null)
 if(tab==='Evolution')plot()
}
function plot(){
 const canvas=$('plot')
 if(!canvas||!data)return
 const c=canvas.getContext('2d'),w=canvas.clientWidth,h=canvas.clientHeight
 if(!w||!h)return
 canvas.width=w*2;canvas.height=h*2;c.scale(2,2)
 const metric=+$('metric').value,series=Object.entries(data.trends)
 const vals=series.flatMap(([,s])=>s.map(row=>row[metric])).filter(x=>x!=null)
 if(!vals.length)return
 let lo=Math.min(...vals),hi=Math.max(...vals)
 if(lo===hi){lo-=.5;hi+=.5}
 const max=series[0][1].at(-1)[0],left=44
 const px=x=>left+(w-left-5)*x/max,py=y=>h-22-(h-33)*(y-lo)/(hi-lo)
 c.font='10px Consolas,monospace';c.fillStyle='#96aac3';c.strokeStyle='#243448'
 for(let j=0;j<=3;j++){
  const y=lo+(hi-lo)*j/3
  c.fillText(fmt(y,hi-lo<3?1:0),0,py(y)+3)
  c.beginPath();c.moveTo(left,py(y));c.lineTo(w-4,py(y));c.stroke()
 }
 for(let j=0;j<4;j++){
  const x=max*j/3
  c.fillText(data.epoch?fmt(x/86400,0)+'d':fmt(x/3600,1)+'h',px(x)-(j===3?25:4),h-4)
 }
 for(const [i,[name,rows]] of series.entries()){
  c.beginPath();c.strokeStyle=colors[i];c.lineWidth=name===data.config.model?2.4:1.35
  let up=true
  for(const r of rows){if(r[metric]==null){up=true;continue}if(up)c.moveTo(px(r[0]),py(r[metric]));else c.lineTo(px(r[0]),py(r[metric]));up=false}
  c.stroke()
 }
 const now=Math.min(max,t+(data.epoch?data.config.day*86400:0))
 c.strokeStyle='#eff6ff99';c.lineWidth=1;c.beginPath();c.moveTo(px(now),5);c.lineTo(px(now),h-20);c.stroke()
}
async function viewHorizon(source,day,model,remember){
 if(busy||data!==source||mode!=='tracked')return
 const c=source.config
 saved.tracked={parent:c.parent,count:c.count,seed:c.seed,hours:c.hours,threshold:c.threshold,model,day}
 controls()
 await run()
 if(data===source)return
 remember(data)
 t=0;panel('Exposure');draw()
 $('sky').scrollIntoView({block:'nearest'})
}
function panel(name){
 const clearProbe=tab==='Exposure'&&name!=='Exposure'
 tab=name
 if(clearProbe)render(data,t,pick,hit)
 document.querySelectorAll('#tabs button').forEach(b=>b.classList.toggle('on',b.textContent===name))
 const box=$('panel'),d=data,c=d.config,r=d.risk,b=d.release
 if(name==='Exposure'){
  showExposure(d,box,api,download,draw,viewHorizon)
 }else if(name==='Evolution'){
  box.innerHTML=select('metric','Cloud evolution',{1:'Active count',2:'10th percentile altitude · km',3:'Median altitude · km',4:'90th percentile altitude · km',5:'RMS spread · km'})+
   '<canvas id="plot"></canvas>'+(d.epoch?'<div class="micro">'+short.map((s,i)=>'<span style="color:'+colors[i]+'">'+s+'</span>').join(' · ')+'</div>':'')+
   note(d.epoch?'From issue through day 180 · 3-day samples. Valid forecasts only. An exit is not a confirmed reentry.':d.release?'New fragments only. Integration stops below 120 km.':'Simulated fleet through the selected window.')
  $('metric').value=d.epoch?'3':'5';$('metric').onchange=plot;plot()
 }else if(name==='Models'){
  box.innerHTML='<h3>Median position error · km</h3><table><tr><th>Model</th>'+d.benchmark.map(r=>'<th>'+r.h+'d</th>').join('')+'</tr>'+
   Object.keys(models).map((m,i)=>'<tr><td style="color:'+colors[i]+'">'+short[i]+'</td>'+d.benchmark.map(r=>'<td>'+fmt(r[m],0)+'</td>').join('')+'</tr>').join('')+
   '<tr><td>Matched</td>'+d.benchmark.map(r=>'<td>'+r.n+'</td>').join('')+'</tr></table>'+
   note('Archived synchronized development data for '+parents[c.parent]+'. All matched fragments, independent of the displayed sample. Errors are against later catalogue fits.')
 }else if(name==='Passes'){
  box.innerHTML=line('Screening distance',c.threshold+' km')+
   (c.mode==='tracked'?note(c.day>=30?'Long-lead passes are illustrative. Use Exposure for cloud forecasts. A missing pass does not establish safety.':'Short-window screening depends on observation age. Refresh orbital elements before interpreting a close approach.'):'')+
   note('Closest pass per pair on interpolated arcs. '+(d.skip?'First 10 min excluded for sibling fragments. ':'')+'Select to jump to TCA. '+(r?'':'No joint covariance. Probability unavailable.'))+
   '<div id="sensitivity"></div><div id="hitlist"></div>'
  const sensitivityButton=()=>{
   if(!hit||r)return
   $('sensitivity').innerHTML='<button class="wide" id="whatif">Pair uncertainty study ↗</button>'
   $('whatif').onclick=pairStudy
  }
  sensitivityButton()
  if(!d.hits.length)$('hitlist').innerHTML=note('No pairs inside this screen on the available arcs.')
  let count=0
  function more(){
   for(const a of d.hits.slice(count,count+50)){
    const btn=document.createElement('button')
    btn.className='pair'+(hit===a?' active':'')
    btn.innerHTML='<span>'+d.objects[a.j].id+' / '+d.objects[a.i].id+'<small>'+clock(a.t)+' · '+fmt(a.speed,3)+' km/s'+(a.edge?' · edge':'')+'</small></span><b>'+km(a.km)+'</b>'
    btn.onclick=()=>{play(false);pick=a.i;$('pick').value=pick;hit=a;t=a.t;orient(d,pick,t);draw()
     document.querySelectorAll('.pair').forEach(b=>b.classList.toggle('active',b===btn));sensitivityButton()}
    $('hitlist').append(btn)
   }
   count+=50
   if(count<d.hits.length){
    const btn=document.createElement('button');btn.className='wide';btn.textContent='More pairs'
    btn.onclick=()=>{btn.remove();more()};$('hitlist').append(btn)
   }
  }
  more()
 }else if(name==='Release'){
  box.innerHTML=line('Packet mass',fmt(b.fragment_kg,2)+' kg')+line('Unresolved mass',fmt(b.residual_kg,2)+' kg')+
    line('Relative kinetic energy',fmt(b.kinetic_J/1000,2)+' kJ')+line('Energy cap',b.energy_limited?'Reached':'Below limit')+
    line('Net momentum',b.momentum_residual.toExponential(1)+' kg m/s')+line('RMS ejection',fmt(b.rms_m_s)+' m/s')+
    line('Tangential IQR',fmt(b.actual_iqr)+' m/s')+
    (b.transfer?line('Held out',({both2009:'2009 pair',...parents})[b.transfer.excluded])+
     line('Requested / applied Δv scale',fmt(b.transfer.requested,3)+' / '+fmt(b.scale,3))+
     note('First 30 days of catalogue data · conditional on observed fragments. The energy limit still applies. Radar detects smaller debris beyond this 11 cm–2 m sample. No total yield inferred.'):'')+
    (b.target?line('Fit / check IQR',fmt(b.target.fit_iqr)+' / '+fmt(b.target.check_iqr)+' m/s')+
      note('Speed equivalents from first tracked mean axes. '+b.target.fit+' fit and '+b.target.check+' check IDs. Energy cap takes precedence over spread matching.'):note('Only the sampled packet is represented. Residual mass shares the center velocity. Partial impacts retain a bulk remnant.'))+
    (b.above_profile?note('Density clamped at 1,100 km for higher samples.'):'')
 }else if(name==='Risk'){
  const mc=r.finite_window,pr=x=>fmt(100*x,3)+'%'
  box.innerHTML='<h3>Conditional probability</h3>'+line('Finite window',pr(mc.probability),'good')+
    '<div style="height:7px;background:#26374b;border-radius:6px;overflow:hidden;margin:6px 0 12px"><div style="height:100%;width:'+mc.probability*100+'%;background:#7fe3ff"></div></div>'+
    line('95% MC interval',mc.interval95.map(pr).join(' – '))+line('Hits',mc.hits+' / '+mc.samples)+
    line('Plane estimate',pr(r.plane_probability),r.plane_warnings.length?'warn':'')+
    line('Relative speed',fmt(r.speed_m_s/1000,3)+' km/s')+
    note(r.plane_warnings.length?'Window edge. The infinite encounter plane can overstate the finite-window probability.':'Simulated joint Gaussian state errors and a short two-body crossing. Interval describes sampling error only.')+
    '<button class="wide" id="jump">Inspect closest approach</button>'
  $('jump').onclick=()=>{play(false);t=r.tca_s;orient(data,pick,t);if(!$('focus').classList.contains('on'))$('focus').click();draw()}
 }else{
  const cov=r.assumptions.covariance
  box.innerHTML=line('Combined radius',c.radius+' m')+line('State correlation',c.correlation)+
   line('Window','240 s')+line('TCA time σ',r.timing_sd_s.toExponential(2)+' s')+
   note('Initial standard deviations per object · x, y, z')+[0,6].map((k,i)=>'<h3>'+d.objects[i].id+'</h3>'+
     line('Position · m',[0,1,2].map(j=>fmt(Math.sqrt(cov[k+j][k+j]),3)).join(', '))+
     line('Velocity · m/s',[3,4,5].map(j=>fmt(Math.sqrt(cov[k+j][k+j]),4)).join(', '))).join('')+note('The export includes both states and the full 12 × 12 covariance.')
 }
}
function download(obj,name){
 const url=URL.createObjectURL(new Blob([JSON.stringify(obj)],{type:'application/json'}))
 const a=document.createElement('a');a.href=url;a.download=name+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)
}
function modal(html){$('content').innerHTML=html;if(!$('dialog').open)$('dialog').showModal()}
function pairStudy(){
 const h=hit,d=data,k=Math.floor(h.t/d.step),relative=[]
 for(let j=k-1;j<=k+2;j++){
  const a=d.states[j]?.[h.i],b=d.states[j]?.[h.j]
  if(!a||!b||h.edge||h.t-30<(d.event&&h.i>=d.packet?0:d.skip)||(d.last_step&&j===d.states.length-1)){
   modal('<h2>Outside the usable interval</h2><p>This study needs an interior pass and four valid consecutive samples. Pick another pair.</p>');return
  }
  relative.push(a.map((x,i)=>x-b[i]))
 }
 modal('<h2>Pair uncertainty study</h2><p>'+d.objects[h.i].id+' / '+d.objects[h.j].id+' · closest separation '+km(h.km)+'</p><p>What if the relative position had a constant isotropic Gaussian offset for 30 seconds before and after closest approach? Enter hypothetical values for both inputs. No measured covariance or velocity uncertainty is available.</p>'+
  '<form id="assume">'+num('sigma','Relative standard deviation per axis · m','',.01,100000,'any')+num('hbr','Combined radius · m','',.01,100,'any')+
  '<button class="primary">Sample assumed errors</button></form><div id="estimate"></div>')
 $('assume').onsubmit=async e=>{
  e.preventDefault()
  const box=$('estimate')
  box.textContent='Sampling…'
  try{
   const s=await api('/sensitivity',{seed:d.config.seed,relative,fraction:h.t/d.step-k,sigma:+$('sigma').value,radius:+$('hbr').value})
   const pct=x=>(100*x).toPrecision(4)+'%'
   box.innerHTML=line('Simulated hits',s.hits+' / '+s.samples)+line('Conditional frequency',s.hits?pct(s.probability):'No sampled hits')+
    line('95% envelope',s.interval95.map(pct).join(' – '))+line('Chord bound',s.bound_m.toPrecision(3)+' m')+
    note('Sampling and interpolation uncertainty only. Zero hits cannot establish zero risk. The result depends on your assumptions.')+'<button id="saveStudy">Export study</button>'
   box.querySelector('button').onclick=()=>download({config:d.config,pair:h,objects:[d.objects[h.i],d.objects[h.j]],...s},'pair-sensitivity')
  }catch(err){box.textContent=err.message}
 }
}
function reconstruction(){
 modal('<h2>Reconstruction lab</h2><p>Independent controlled fixture · seed 7. Fit a common release time, impulses and effective area from six hours of synthetic observations. Five fragments are selected within the solver bounds. The generator uses Cartesian RK4 and the inverse model uses equinoctial dynamics.</p>'+
 select('noise','Position noise per axis',{0:'0 m',10:'10 m',50:'50 m'})+'<button class="primary" id="recover">Run reconstruction</button><div id="fit"></div>')
 $('noise').value='10'
 $('recover').onclick=async()=>{
  const btn=$('recover'),fit=$('fit');btn.disabled=true
  fit.textContent='Fitting release time and fragment histories…'
  try{
   const d=await api('/reconstruct',{noise:+$('noise').value})
   fit.innerHTML=line('Known / recovered time',fmt(d.truth_s,2)+' / '+fmt(d.recovered_s,2)+' s')+line('Failed fits',d.failed)+
   '<table><tr><th>ID</th><th>Δv error · m/s</th><th>A/m error</th><th>24 h error · m</th></tr>'+
   d.fits.map(a=>'<tr><td>'+a.id+'</td><td>'+fmt(a.dv_error,4)+'</td><td>'+fmt(a.relative_area_error*100,2)+'%</td><td>'+fmt(a.error_24h_m)+'</td></tr>').join('')+'</table>'+
   note('Synthetic exponential atmosphere and known parent state. No real release estimate.')+'<button id="savefit">Export fits</button>'
   $('savefit').onclick=()=>download(d,'controlled-reconstruction')
  }catch(e){fit.textContent=e.message}finally{btn.disabled=false}
 }
}
$('info').onclick=()=>modal('<h2>Odyssey · Methods</h2><p>Live elements use an instantaneous two-body approximation. Gravity shows the central term only. Drag to rotate. Scroll to zoom. Pick an object or select a close pass to jump to its predicted time. Focus switches to a relative position view. Export saves the current run, including positions and velocities.</p><h3>Data and frames</h3><p>Artificial mode uses simulated histories. Archive mode uses development prefixes near day 120, with the entire event held out during training. SGP4 and three relaxation or constant-rate forecasts share a UTC clock. No forecasts are reset. The optional Earth texture is illustrative, with mean sidereal rotation for tracked arcs. Controlled scenarios use a local inertial clock.</p><h3>Cloud exposure</h3><p>Tracked cloud → Exposure compares the same sample at 30, 90 and 180 days from issue, independently of playback. The circular probe orbits for one period centered on that date. Fixed uses 15-second trajectory samples with swept segments. Mixed averages over fragment mean anomaly with 512 quadrature points. Same IDs requires valid arcs under all six methods. The dashed orbit represents geometry only. Peak plane finds the highest mixed exposure on the grid. A fragment-second measures one fragment inside the neighborhood for one second, summed over fragments.</p><h3>Breakup and decay</h3><p>The 11 cm to 2 m satellite branch uses NASA-based size, area and collision speed priors, followed by momentum and energy constraints. Rotation-aware drag uses Cd 2.2 and a fixed orbit-averaged MSIS profile for 15 December 2021. The yield law estimates a count in the 11 cm–2 m band. Only sampled bodies and explicitly modeled remnants can collide. The controlled fleet uses swept spherical contact. Sibling pairs are excluded for ten minutes. The two-stage test deliberately targets a fragment. Neural follow-up is an isolated day-nine comparison after simulated tracking.</p><h3>Close approaches</h3><p>Cubic Hermite interpolation refines the closest pass per pair between samples. It does not predict impacts from distance alone. Only the controlled encounter includes joint state uncertainty, a hard-body radius and finite-window collision sampling.</p><p>Globe imagery · NASA Blue Marble / WorldWind. See the local methods guide for assumptions and references.</p>')
$('close').onclick=()=>$('dialog').close()
$('export').onclick=()=>{
 if(data?.live){
  const obj=data.objects[pick],v=state(data,t,pick)
  if(data.visible.has(pick))download({source:data.config,object:obj,at:t,utc:data.config.epoch+t,
    state:v?Array.from(v):null,units:'TEME km and km/s',provider:'CelesTrak GP / SGP4 estimate'},'odyssey-live-'+obj.id)
 }else if(root)download(data.forecast||{...root,exposure:exportStudy(root)},'odyssey-'+(data.forecast?'day9':root.config.mode)+'-'+root.config.seed)
}
$('returnCloud').onclick=()=>{
 play(false)
 const old=returnPoint;returnPoint=null
 display(old.data,old)
}
$('learned').onclick=async()=>{
 play(false)
 const req={root:root.config,depth,id:data.objects[pick].id}
 modal('<h2>Simulated tracking · '+req.id+'</h2><div id="forecast">Fitting eight past arcs and propagating day 9…</div>')
 const box=$('forecast')
 try{
  const f=await api('/forecast',req)
  const clips=Math.max(...Object.values(f.clipped_features))
  box.innerHTML=note('Experimental continuation in isolation. Days 1–8 are simulated tracking. Day 9 is held out of the fits.')+
   line('Worst daily fit RMS',fmt(Math.max(...f.fit_rms_km),3)+' km')+
   line('Max features clipped',clips+' / 11',clips?'warn':'')+
   (clips?note('Extrapolation warning. At least one ensemble clipped '+[...new Set(Object.values(f.clipped_names).flat())].join(', ')+'.'):'')+
   '<h3>Distance from J2 + drag · km</h3><table><tr><th>Model</th><th>+6 h</th><th>+12 h</th><th>+24 h</th></tr>'+
   Object.entries(models).map(([k,v])=>'<tr><td>'+v+'</td>'+[6,12,24].map(h=>'<td>'+fmt(f.discrepancy_km[k][h],3)+'</td>').join('')+'</tr>').join('')+'</table>'+
   note('Synthetic comparison only. Collision detection stays on the numerical trajectories.')+
   '<button id="watchForecast" class="wide">Play forecast on globe</button><button id="saveForecast" class="wide">Export paths</button>'
  $('saveForecast').onclick=()=>download({request:req,...f},'odyssey-forecast-'+f.id)
  $('watchForecast').onclick=()=>{
   returnPoint={data,t,pick,hit,tab,speed:$('speed').value}
   $('dialog').close()
   const keys=['shared','regression','least_squares','sgp4','numerical']
   display({config:{mode:'forecast'},forecast:{...f,request:req},rotation:data.rotation+8*86400*7.292115e-5,
    step:f.step,duration:86400,frame:'Synthetic inertial',hits:[],
    objects:keys.map(k=>({id:models[k]||'Numerical J2'})),
    states:f.states.shared.map((_,i)=>keys.map(k=>f.states[k][i]))})
   $('sky').scrollIntoView({block:'nearest'})
  }
 }catch(e){box.textContent='Forecast unavailable · '+e.message}
}
$('modes').querySelectorAll('button').forEach(b=>b.onclick=()=>{
 if(busy)return
 if(mode===b.dataset.mode){if(data?.event)$('undo').click();return}
 mode=b.dataset.mode;document.querySelectorAll('#modes button').forEach(x=>x.classList.toggle('on',x===b));controls();run()
})
form.oninput=()=>{$('run').textContent='Apply changes →'}
form.onsubmit=e=>{e.preventDefault();run()}
$('run').onclick=()=>run()
$('play').onclick=()=>{if(!data)return;if(t>=data.duration)t=0;play(!playing)}
$('rewind').onclick=()=>{play(false);t=0;draw()}
$('time').oninput=()=>{play(false);t=+$('time').value;draw()}
$('pick').onchange=()=>{if(!data||busy)return;hit=null;pick=+$('pick').value;if(data.live)return selectLive(pick);orient(data,pick,t);draw();if(tab==='Passes')panel(tab)}
$('speed').onchange=()=>{synced=false;last=performance.now();draw()}
window.onresize=()=>{if(tab==='Evolution')plot()}
function advanceContact(){
 if(!data.next||busy)return
 const speed=$('speed').value
 if(!prior)prior={data:root,t:0,pick:0,tab:'Evolution',speed}
 depth++
 display(data.next)
 $('speed').value=speed
}
function tick(now){
 if(playing&&data&&now-last>=32){
  const speed=parseInt($('speed').value)
  t=Math.min(data.duration,synced&&data.live?Math.max(0,Date.now()/1000-data.config.epoch):t+Math.min(.25,(now-last)/1000)*speed);last=now
  if(data.live){
   if(!prefetch&&t>=data.duration-Math.max(90,speed*8))prefetch=windowAt(data.config.epoch+data.duration-30).catch(()=>null)
   if(t>=data.duration){if(synced&&Date.now()/1000-data.config.epoch>data.duration+60)openLive();else roll(data)}
  }else if(t>=data.duration){
   if(data.next)advanceContact()
   else if(data.config.mode==='fleet'&&data.config.geometry==='random'&&!data.halt)t=0
   else play(false)
  }
  draw()
 }
 requestAnimationFrame(tick)
}
controls();run();requestAnimationFrame(tick)
