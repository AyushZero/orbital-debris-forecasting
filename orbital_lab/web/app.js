import {timeline,syncLog} from './timeline.js'
import {state,render,orient,reset} from './globe.js'
import {overview} from './overview.js'
import {review} from './assessment.js'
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
$('follow').onclick=()=>{
 if($('focus').classList.contains('on'))$('focus').click()
 if($('relative').classList.contains('on'))$('relative').click()
 follow(!following);draw()
}
for(const id of ['focus','relative'])$(id).addEventListener('click',()=>follow(false))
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
 for(const id of ['after','continuation','learned','restartDemo','summaryCard'])$(id).hidden=true
 $('tabs').parentElement.hidden=$('modes').parentElement.hidden=true
 $('earthMode').classList.add('on');$('fleetMode').classList.remove('on')
 $('now').hidden=false
 $('contact').innerHTML=''
 $('time').max=d.duration;timeline(d,d,0);$('tend').textContent=''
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
 if(data?.live||data?.event||data?.config.preset||mode!=='fleet'){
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
 const op=data.operation
 const screen_source=op?.snapshot&&source.preset?{mode:'live',snapshot:op.snapshot,epoch:op.epoch,
   auto:source.auto,mass:op.request.neighbor_mass_kg,radius:op.request.neighbor_radius_m}:null
 return {mode:'event',source,target:data.objects[pick].id,at:t,kind,...(partner?{partner}:{}),...(screen_source?{screen_source}:{}),
  count:value('pieces'),mass:value('targetMass'),impactor:value('impactor'),angle:value('angle'),
  yield_mode:$('yieldMode').value,explosion_scale:value('explosionScale'),
  energy:value('budget'),seed:value('eventSeed'),hours:value('eventHours'),
  threshold:value('eventScreen'),density:value('eventDensity')}
}
// Event editor uses the paused clock. State reconstruction stays on the server.
$('customEvent').onclick=()=>editor('incoming')
$('comparePaths').onclick=()=>editor('engines')
function editor(initial){
 if(busy||!data||data.live&&!data.visible.has(pick))return
 play(false)
 const d=data, sel=pick, tracked=d.config.mode==='tracked'
 const epoch=d.live?d.config.epoch:tracked?Date.parse(d.epoch)/1000:d.config.preset?Date.parse(d.config.preset.epoch_utc)/1000:null
 const clampTime=Math.min(d.duration,t)
 const number=(id,label,value,min,max)=>num('ce-'+id,label,value,min,max,'any')
 const val=id=>$('ce-'+id).valueAsNumber
 const triple=(id,label,v,limit)=>'<fieldset><legend>'+label+'</legend><div class="vectors">'+
  v.map((x,i)=>number(id+i,'RTN'[i]+' / '+'XYZ'[i],x,-limit,limit)).join('')+'</div></fieldset>'
 const vec=id=>[0,1,2].map(i=>val(id+i))
 modal('<h2>Scenario studio</h2><p id="ce-object"></p><form id="studio">'+
  select('ce-kind','Operation',{incoming:'Incoming object · propagate',detach:'Component detachment',directed:'Directional explosion',collision:'Forced impact · vector',engines:'Propagator comparison'})+
  '<div class="split">'+number('at','Scene offset · s',+clampTime.toFixed(6),0,d.duration)+
  num('ce-hours','Forecast window · h',$('eventHours').value,1,24)+'</div><div id="ce-clock" class="note"></div>'+
  '<div id="ce-inputs"></div><div id="ce-feedback" role="status"></div>'+
  '<button class="primary wide" id="ce-submit">Simulate</button></form><div id="ce-results"></div>')
 $('ce-object').textContent=d.objects[sel].id+' · '+d.frame+(tracked?' · '+models[d.config.model]:'')
 $('ce-kind').value=initial
 if(epoch!=null){
  $('ce-clock').innerHTML='<label for="ce-utc">Start UTC · '+(d.live?'±48 h from snapshot view':'within this scene')+'</label><input type="datetime-local" id="ce-utc" step="0.001" required>'
  if(d.live){$('ce-at').min=-172800;$('ce-at').max=172800}
  $('ce-utc').oninput=()=>{
   const delta=$('ce-utc').valueAsNumber/1000-epoch
   $('ce-at').value=Number.isFinite(delta)?delta.toFixed(6):''
  }
 }
 const clockLabel=()=>{
  if(epoch==null)$('ce-clock').textContent='Local inertial clock · '+clock(val('at'))
  else $('ce-utc').value=Number.isFinite(val('at'))&&$('ce-at').checkValidity()?
    new Date(1000*(epoch+val('at'))).toISOString().slice(0,-1):''
 }
 $('ce-at').oninput=clockLabel;clockLabel()
 function inputs(){
  const kind=$('ce-kind').value
  const incoming=kind==='incoming', detached=kind==='detach', cone=kind==='directed', comparison=kind==='engines'
  $('ce-results').replaceChildren()
  $('ce-feedback').textContent=''
  $('ce-submit').textContent=comparison?'Compute eligible paths':incoming?'Propagate object':kind==='collision'?'Force impact':'Release'
  const info=tracked?'Tracked populations support close-pass screening only.':(d.live?$('liveAuto').checked:d.config.auto!==false)?
   'Physical contacts can create secondary clouds.':'Screen only. Automatic contacts are off.'
  $('ce-inputs').innerHTML=(tracked?select('ce-parent','Parent and background engine',models):'')+(comparison?
   number('am','Numerical area / mass · m²/kg',d.objects[sel].area??.01,.000001,1)+
   note(tracked?'All four history forecasts retain their original issue time. Numerical J2 + drag starts at the selected model state.':
   d.live?'SGP4 plus numerical J2 + drag. A single catalogue element set cannot supply the history required by the learned models.':
   'Controlled state · numerical J2 + drag only. Select Tracked cloud to compare all five engines.'):
   select('ce-frame','Vector components',{rtn:'RTN · instantaneous local axes',inertial:d.live||tracked?'TEME · inertial axes':'Controlled inertial XYZ'})+
   note('R outward · T transverse along flight · N orbit normal. Velocities use inertial differences, without a rotating-frame correction.')+
   (incoming?triple('p','Position · km',[1,0,0],100000)+note('RTN uses position and velocity offsets from the selected object. Inertial uses absolute Earth-centred position and velocity. Both are evaluated at the chosen start. No forced impact.'):'')+
   (cone?triple('v','Ejection axis · normalized',[0,1,0],1e6):
    triple('v',incoming?'Velocity · m/s':'Velocity relative to original parent · m/s',incoming?[0,-10,0]:detached?[.2,-1.5,.5]:[0,-1000,0],detached?1000:90000))+
   pair(number('mass',cone?'Ejecta mass cap · kg':kind==='collision'?'Impactor mass · kg':'Object mass · kg',cone?100:10,kind==='collision'?.01:.001,kind==='collision'?5000:50000),
      cone?number('cone','Cone half-angle · °',30,0,180):kind==='collision'?number('energy','Energy cap · J',$('budget').value,1,1e7):number('radius','Hard radius · m',.2,.001,100))+
   (incoming||detached?number('area','Cross section · m²',.1,.000001,10000):'')+
   (incoming?'<details><summary>Initial uncertainty · optional</summary>'+
    pair(number('ps','Position σ · m',0,0,10000),number('vs','Speed component σ · m/s',0,0,100))+
    note('Independent ±σ perturbations per axis. The nominal path drives contacts. No collision probability inferred.')+'</details>':'')+
   (kind==='collision'?note('Co-located at start. The vector replaces the angle and any selected partner.'):
   number('targetR',incoming?'Selected body radius · m':'Survivor radius · m',d.live?$('assumeR').value:d.objects[sel].radius_m??d.config.radius??.5,.001,100))+
   (cone||detached?number('survivor','Survivor A/m · m²/kg',d.objects[sel].area??.01,.000001,1)+note('Parent recoil included. Same-release contacts excluded for 10 minutes.'):'')+
   note(info+' Target '+$('targetMass').value+' kg · '+$('pieces').value+' pieces max · screen '+$('eventScreen').value+' km. Other settings use the event controls behind this window.'))
  if(tracked)$('ce-parent').value=d.config.model
 }
 $('ce-kind').onchange=inputs;inputs()
 $('studio').oninput=()=>{$('ce-results').replaceChildren()}
 $('studio').onsubmit=async ev=>{
  ev.preventDefault()
  if(data!==d||pick!==sel||busy)return
  const kind=$('ce-kind').value
  const req=eventSettings(kind)
  delete req.partner
  if(tracked)req.source={...req.source,model:$('ce-parent').value}
  req.at=val('at');req.hours=val('hours')
  if(d.live&&(req.at<0||req.at>d.duration)){
   req.source.epoch+=req.at
   req.at=0
  }
  if(kind==='engines')req.custom={area_mass:val('am')}
  else{
   const o=req.custom={frame:$('ce-frame').value}
   if(kind==='collision'){
    req.impactor=val('mass');req.energy=val('energy');o.velocity=vec('v')
   }else{
    o.mass_kg=val('mass');o.target_radius_m=val('targetR')
    if(kind!=='incoming')o.survivor_am=val('survivor')
    if(kind==='directed'){o.direction=vec('v');o.cone_deg=val('cone')}
    else{
     o.velocity=vec('v');o.area_m2=val('area');o.radius_m=val('radius')
     if(kind==='incoming'){
      o.position=vec('p')
      o.position_sigma_m=val('ps')
      o.velocity_sigma_m_s=val('vs')
     }
    }
   }
  }
  const feedback=$('ce-feedback'), form=$('studio')
  $('ce-results').replaceChildren()
  feedback.textContent='Propagating…'
  busy=true
  for(const el of form.elements)el.disabled=true
  try{
   const next=await api('/run',req)
   if(!form.isConnected||!$('dialog').open)return
   feedback.textContent=''
   const old={data:d,pick:sel,t,hit,tab,speed:$('speed').value,following,partner:$('partner').value}
   if(kind==='engines')return comparisonView(next,old)
   prior=old;root=next;depth=0
   $('dialog').close();display(next)
  }catch(err){feedback.textContent=err.message}
  finally{busy=false;for(const el of form.elements)el.disabled=false}
 }
}
function comparisonView(result,old){
 const paths=result.paths, keys=Object.keys(paths)
 const labels={...models,numerical:'Numerical J2 + drag'}
 const box=$('ce-results')
 const last=paths.numerical.states.length-1
 const distance=x=>x==null?'Exited':km(x)
 box.innerHTML='<h3>Separation from numerical path</h3><table><tr><th>Engine</th><th>Start</th><th>End</th><th>Passes</th></tr>'+
  keys.map(k=>'<tr><td>'+labels[k]+'</td><td>'+distance(paths[k].separation_km[0])+'</td><td>'+distance(paths[k].separation_km[last])+'</td><td>'+(paths[k].passes?.length??'—')+'</td></tr>').join('')+'</table>'+
  note((old.data.live?'No catalogue screening in this overlay. ':('Passes within '+result.request.threshold+' km against the same surrounding paths. '))+'Separation measures model disagreement. No collision decisions use this overlay.'+(result.artificial?' Artificial histories.':''))+
  select('ce-engine','Follow on globe',Object.fromEntries(keys.map(k=>[k,labels[k]])))+
  '<div class="split"><button id="ce-watch">View paths</button><button id="ce-export">Export paths</button></div>'
 $('ce-export').onclick=()=>download(result,'odyssey-paths')
 $('ce-watch').onclick=()=>{
  returnPoint=old
  const index=keys.indexOf($('ce-engine').value)
  $('dialog').close()
  display({config:{mode:'forecast'},forecast:{...result,comparison:true},rotation:result.rotation,
   step:result.step,duration:last*result.step,frame:result.frame,hits:[],
   objects:keys.map(k=>({id:labels[k]})),states:paths.numerical.states.map((_,i)=>keys.map(k=>paths[k].states[i]))},
   {pick:index,t:0,speed:'60×'})
 }
 box.scrollIntoView({block:'nearest'})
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
 if(old.mode){
  mode=old.mode;controls()
  document.querySelectorAll('#modes button').forEach(b=>b.classList.toggle('on',b.dataset.mode===mode))
 }
 root=old.root||old.data;depth=old.depth||0;display(old.data,old)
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
  // Follow the lighter collision parent only if the solver found a contact.
  if(root?.demo?.event?.kind==='directed'&&data.next){
   const [target,piece]=data.next.event.parents.map(id=>data.objects.findIndex(o=>o.id===id))
   if(target>=0&&piece>=0){
    data.chase={target,piece}
    if(!restore)pick=piece
   }
  }
  const assessment=root?.assessment
  $('summaryCard').hidden=!assessment||!!data.forecast
  if(assessment&&!data.forecast){
   $('summaryText').textContent=assessment.encounters.length+' passes · '+assessment.contacts+' contacts · '+assessment.entries.length+' entries'+
    (assessment.coverage[0].eligible!=null?' · '+assessment.affected+' catalogue IDs in screen':' · scenario population')
   data.flags=assessment.encounters.filter(x=>x.segment===depth&&x.position)
  }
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
  if(!data.forecast&&root?.contacts?.length){
   const list=document.createElement('button')
   list.id='contactList';list.className='wide'
   list.textContent='Contact timeline · '+root.contacts.length
   list.onclick=contactTimeline
   $('contact').append(list)
  }
  $('undo').hidden=!prior; $('undo').textContent=depth?'Restore initial scene':'Restore parent'
  $('trigger').hidden=!['tracked','fleet'].includes(mode)
  for(const el of [form,$('run'),$('extra'),$('caveat')])el.hidden=!!data.event
  if(mode==='fleet'){
   $('targetMass').value=data.objects[pick].mass
   $('source').textContent='CONTROLLED  /  SATELLITES'
   $('sceneName').textContent=$('geometry').selectedOptions[0].textContent
   $('stamp').textContent=c.count+' satellites · J2 + drag · '+(c.auto?'Auto contacts':'Screen only')
   if(c.preset){
    $('sceneName').textContent=c.preset.title
    $('stamp').textContent=c.preset.epoch_utc+' · J2 + drag'
    for(const el of [form,$('run'),$('extra'),$('caveat')])el.hidden=true
   }
  }
  if(data.event){
   const e=data.event,b=data.release, incoming=c.kind==='incoming'
   $('source').textContent='SIMULATED  /  '+c.kind.toUpperCase()
   $('sceneName').textContent=c.target+' · '+resolved+' fragments'
   $('stamp').textContent='Released at '+clock(c.at)+' · J2 + drag'
   $('eventInfo').innerHTML=line(({incoming:'Reference',directed:'Directional',detach:'Detachment',collision:'Collision'})[c.kind]||'Breakup',c.target)+
    (e.generation?line('Automatic contact '+e.generation,fmt(e.contact_m,3)+' m'):'')+
    line('Regime',b.law.regime)+(b.law.expected==null?'':line('Expected · 11 cm–2 m',fmt(b.law.unconstrained??b.law.expected,1))+line('Simulated sample',resolved+' / cap '+b.law.limit))+
    line(e.operation?'Input model':'Parent model',e.operation?(data.objects[0].ephemeris?'Supplied samples':'State + J2 + drag'):e.source_mode==='live'?'SGP4 / scenario':c.source.mode==='tracked'?models[c.source.model]:'J2 + drag')+
    (e.collision?line('Relative velocity',fmt(e.collision.relative_m_s/1000,3)+' km/s')+
     line('Center velocity change',fmt(Math.hypot(...e.center_si.slice(3).map((v,j)=>v-e.parent_si[j+3])),2)+' m/s'):'')+
    (incoming?line('Incoming mass',fmt(b.fragment_kg,3)+' kg'):line('Ejection energy',fmt(b.kinetic_J/1000,2)+' kJ')+
    line('RMS kick',fmt(b.rms_m_s,2)+' m/s'))+'<div id="spread"></div>'
   if(e.source_mode==='live'){
    $('source').textContent='HYPOTHETICAL / '+c.kind.toUpperCase()
    $('undo').textContent='Return to snapshot'
    if(e.subject)$('sceneName').textContent=e.subject.name+' · '+resolved+' fragments'
    if(e.utc)$('stamp').textContent=e.utc.slice(0,19).replace('T',' ')+' UTC'
    if(e.collision?.partner)$('eventInfo').innerHTML+=line('Forced partner',e.collision.partner.name)+line('Estimated separation at start',km(e.collision.original_distance_km))
    if(e.catalogue){
     const n=e.catalogue
     $('eventInfo').innerHTML+=line('Screened neighbors',n.eligible-n.unavailable)+line('In screen / displayed',n.within+' / '+n.shown)+note('Active catalogue re-screened after contacts. Masses and radii are assumed.')
    }
   }
   if(incoming||c.kind==='detach'){
    $('sceneName').textContent=incoming?'Incoming object · '+c.target:'Component · '+c.target
    if(incoming&&!e.utc)$('stamp').textContent='Start '+clock(c.at)+' · J2 + drag'
   }
   if(b.boundary_s!=null)$('eventInfo').innerHTML+=line('120 km boundary',fmt(b.boundary_s,3)+' s')
   if(e.auto!=null)$('eventInfo').innerHTML+=line('Contacts',e.auto?'Auto-resolve':'Screen only')
   if(b.recoil_m_s)$('eventInfo').innerHTML+=line('Survivor recoil',fmt(Math.hypot(...b.recoil_m_s),4)+' m/s')
   if(b.axis_eci)$('eventInfo').innerHTML+=line('Cone half-angle',fmt(b.cone_deg)+'°')
  }
  $('restartDemo').hidden=!root?.demo||!!data.forecast
  if(root?.demo&&data.event){
   $('undo').hidden=!prior
   $('undo').textContent='Return to previous scene'
   $('source').textContent='SCENARIO / '+(data.event.operation||c.kind).toUpperCase()
   $('stamp').textContent=data.event.utc||root.demo.epoch_utc
   if(data.event.operation||(!depth&&root.demo.event?.kind==='directed'))$('sceneName').textContent=root.demo.title
   if(data.chase){
    const {piece,target}=data.chase
    $('eventInfo').innerHTML+=line('Next simulated impact',data.objects[piece].id+' → '+data.objects[target].id)+line('Component mass',fmt(data.objects[piece].mass,2)+' kg')
   }
   if(!data.event.operation&&(c.kind==='incoming'||c.kind==='detach')){
    data.reference=data.objects.findIndex(o=>o.id===(c.kind==='incoming'?c.target:'Survivor'))
    const pass=data.hits.find(h=>h.j===0&&h.i===data.reference)
    if(pass)$('eventInfo').innerHTML+=line(data.next&&data.next.event.parents.includes('Incoming')?'First contact':'Closest screened pass',km(pass.km)+' · '+fmt(pass.t,3)+' s')
   }
  }
  $('frame').textContent=data.frame+'   /   '+data.step+' s samples   /   km · km/s'
  $('legend').innerHTML='<span><i></i>Selection</span><span><i style="background:'+(data.release?'#ff996e':'#ffffff')+'"></i>Object</span><span><i style="background:#ff7a45"></i>Pair</span>'
  if(data.event)$('legend').innerHTML='<span><i></i>Selected</span><span><i style="background:white"></i>Other</span><span><i style="background:#ff996e"></i>Debris</span>'
  $('pick').innerHTML=data.objects.map((o,i)=>opt(i,(mode==='tracked'&&!data.artificial?'NORAD ':'')+o.id+(o.name?' · '+o.name:''))).join('')
  $('time').max=data.duration;$('tend').textContent=clock(data.duration)
  $('pick').value=pick
  $('speed').value=restore?.speed??(mode==='encounter'||(data.event&&prior?.speed==='1×')?'1×':mode==='fleet'&&!data.next?'10×':'60×')
  timeline(data,root,depth,a=>{
   if(busy)return
   play(false);pick=a.i;$('pick').value=pick;hit=a;t=a.t
   orient(data,pick,t);panel('Passes');draw()
  })
  if(data.forecast){
   const compare=data.forecast.comparison
   $('continuation').querySelector('h2').textContent=compare?'Engine comparison':'Day 9 · synthetic tracking'
   $('continuation').querySelector('.note').textContent='Select an engine in the ID menu. Distances are relative to numerical J2 + drag. These paths do not trigger impacts.'
   $('returnCloud').textContent=compare?'Return to scene':'Return to cloud'
   if(compare){
    $('source').textContent='MODEL COMPARISON'
    $('sceneName').textContent=data.forecast.request.target+' · '+data.objects.length+' paths'
    $('stamp').textContent='Common clock · forecast differences only'
   }else{
   $('source').textContent='EXPERIMENTAL  /  DAY 9'
   $('sceneName').textContent=data.forecast.id+' · five forecasts'
   $('stamp').textContent=Object.values(data.forecast.clipped_features).some(Boolean)?'Extrapolation · clipped model inputs':'Eight synthetic daily fits · one held-out day'
   }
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
 if(c.preset&&$('targetMass').dataset.selected!==o.id){
  $('targetMass').dataset.selected=o.id
  $('targetMass').value=o.mass
 }
 syncLog(t)
 $('time').value=t;fill($('time'));$('clock').textContent=clock(t)
 $('duration').textContent=d.epoch?new Date(Date.parse(d.epoch)+1000*t).toISOString().slice(0,19).replace('T',' ')+' UTC':'T + '+fmt(t,2)+' s'
 const active=d.live?d.visible.size:d.objects.filter((_,i)=>state(d,t,i)).length
 if(d.event){
  const count=d.release.law.resolved
  const cloud=Array.from({length:count},(_,i)=>state(d,t,i)).filter(Boolean)
  const mean=[0,1,2].map(k=>cloud.reduce((s,p)=>s+p[k],0)/cloud.length)
  const spread=Math.sqrt(cloud.reduce((s,p)=>s+mean.reduce((r,x,k)=>r+(x-p[k])**2,0),0)/cloud.length)
  $('spread').innerHTML=line(c.kind==='incoming'?'Incoming active':'Active fragments',cloud.length+' / '+count)+line('RMS spread',cloud.length?km(spread):'—','good')
 }
 $('topstats').innerHTML=d.risk?stat(fmt(d.risk.miss_m,2),'Miss · m')+stat(fmt(d.risk.tca_s,2),'TCA · s'):
  stat(active,'Active')+stat(d.objects.length-active,'Exited')+stat(d.hits.length,'Pairs ≤ '+c.threshold+' km')
 if(d.chase&&pick===d.chase.piece&&s){
  const target=d.objects[d.chase.target],v=state(d,t,d.chase.target)
  if(v)$('topstats').innerHTML=stat(fmt(o.mass,1)+' kg',o.id)+stat(km(Math.hypot(...s.slice(0,3).map((x,j)=>x-v[j]))),'To '+target.id)+stat(clock(Math.ceil(Math.max(0,d.duration-t))),'To contact')
 }
 if(d.reference>0){
  const object=state(d,t,0),reference=state(d,t,d.reference)
  if(object&&reference){
   const gap=km(Math.hypot(...object.slice(0,3).map((x,j)=>x-reference[j])))
   const rate=fmt(Math.hypot(...object.slice(3).map((x,j)=>x-reference[j+3]))*1000,1)
   $('topstats').innerHTML=stat(gap,'Separation')+stat(rate,'Relative m/s')+stat(fmt(t,2),'Elapsed s')
   $('spread').innerHTML=line('Distance to '+d.objects[d.reference].id,gap,'good')
  }
 }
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
 if(d.baseline&&pick===0){
  const i=Math.min(Math.round(t/d.step),d.baseline.length-1)
  const diff=d.assessment.deviation_km[i]
  html+=line('Offset · nearest sample',diff==null?'Unavailable':km(diff))+note('Dashed line shows the original path.')
 }
 if(o.kick!=null)html+=line('Mass / A:m',fmt(o.mass,3)+' kg · '+fmt(o.area,3)+' m²/kg')+line('Impulse speed',fmt(o.kick)+' m/s')
 else if(o.area!=null)html+=line('Area / mass',fmt(o.area,3)+' m²/kg')
 if(o.exit_s!=null)html+=line('First invalid sample',clock(o.exit_s),'warn')
 if(hit){
  const a=state(d,t,hit.i),b=state(d,t,hit.j)
  if(a&&b)html+=line('Pair separation',km(Math.hypot(...a.slice(0,3).map((v,j)=>v-b[j]))),'warn')
 }
 $('state').innerHTML=html
 if(d.forecast){
  const ref=state(d,t,d.objects.length-1)
  const dist=s&&ref?km(Math.hypot(...s.slice(0,3).map((x,i)=>x-ref[i]))):'Unavailable'
  $('deviation').innerHTML=line('Separation',dist,'good')
  if(d.forecast.comparison){
   const passes=Object.values(d.forecast.paths)[pick].passes
   if(passes)$('deviation').innerHTML+=line('Screened pairs',passes.length)+
    (passes.length?line('Closest · '+passes[0].id,km(passes[0].km)+' at '+clock(passes[0].t)):'')
  }
  $('topstats').innerHTML=stat(d.forecast.comparison?'Overlay':'Day 9','Forecast')+stat(dist,'Separation')
 }
 $('learned').hidden=o.kick==null||pick>=(d.packet??c.count)
 if(following&&!$('focus').classList.contains('on'))orient(data,pick,t,true)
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
   note(d.epoch?'From issue through day 180 · 3-day samples. Valid forecasts only. An exit is not a confirmed reentry.':c.kind==='incoming'?'Injected object only. Select Passes to inspect encounters.':d.release?'New fragments only. Integration stops below 120 km.':'Simulated fleet through the selected window.')
  $('metric').value=d.epoch||['incoming','detach'].includes(c.kind)?'3':'5';$('metric').onchange=plot;plot()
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
  if(c.kind==='incoming'){
   const a=b.sensitivity
   box.innerHTML=line('Injected mass',fmt(b.fragment_kg,3)+' kg')+line('Hard radius',fmt(c.custom.radius_m,3)+' m')+
    (b.boundary_s?line('120 km boundary',fmt(b.boundary_s,3)+' s'):'')+
    (a?line('Perturbed paths',a.samples)+line('Max offset at '+fmt(a.times_s.at(-1))+' s',a.max_offset_km.at(-1)==null?'Incomplete':km(a.max_offset_km.at(-1)))+
     note('One input axis at a time. The export includes the offset history. This is a sensitivity check only.'):'')+
    note('Free trajectory. No forced impact. Hard-body contacts depend on assumed radii. Integration stops at 120 km. No ablation or material failure model.')
   return
  }
  box.innerHTML=line('Packet mass',fmt(b.fragment_kg,2)+' kg')+line(b.recoil_m_s?'Survivor mass':'Unresolved mass',fmt(b.residual_kg,2)+' kg')+
    line('Relative kinetic energy',fmt(b.kinetic_J/1000,2)+' kJ')+line('Energy cap',b.energy_limited?'Reached':'Below limit')+
    line('Net momentum',b.momentum_residual.toExponential(1)+' kg m/s')+line('RMS ejection',fmt(b.rms_m_s)+' m/s')+
    line('Tangential IQR',fmt(b.actual_iqr)+' m/s')+
    (b.transfer?line('Held out',({both2009:'2009 pair',...parents})[b.transfer.excluded])+
     line('Requested / applied Δv scale',fmt(b.transfer.requested,3)+' / '+fmt(b.scale,3))+
     note('First 30 days of catalogue data · conditional on observed fragments. The energy limit still applies. Radar detects smaller debris beyond this 11 cm–2 m sample. No total yield inferred.'):'')+
    (b.recoil_m_s?note('Momentum and energy include survivor recoil.'):b.target?line('Fit / check IQR',fmt(b.target.fit_iqr)+' / '+fmt(b.target.check_iqr)+' m/s')+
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
  $('jump').onclick=()=>{play(false);t=r.tca_s;orient(data,pick,t);if(!$('relative').classList.contains('on'))$('relative').click();draw()}
 }else{
  const cov=r.assumptions.covariance
  box.innerHTML=line('Combined radius',c.radius+' m')+line('State correlation',c.correlation)+
   line('Window','240 s')+line('TCA time σ',r.timing_sd_s.toExponential(2)+' s')+
   note('Initial standard deviations per object · x, y, z')+[0,6].map((k,i)=>'<h3>'+d.objects[i].id+'</h3>'+
     line('Position · m',[0,1,2].map(j=>fmt(Math.sqrt(cov[k+j][k+j]),3)).join(', '))+
     line('Velocity · m/s',[3,4,5].map(j=>fmt(Math.sqrt(cov[k+j][k+j]),4)).join(', '))).join('')+note('The export includes both states and the full 12 × 12 covariance.')
 }
}
function download(obj,name,pretty=false){
 const url=URL.createObjectURL(new Blob([JSON.stringify(obj,null,pretty?2:0)],{type:'application/json'}))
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
 }else if(root)download(data.forecast||{...root,exposure:exportStudy(root)},'odyssey-'+(data.forecast?.comparison?'paths':data.forecast?'day9':root.config.mode)+'-'+root.config.seed)
}
$('returnCloud').onclick=()=>{
 play(false)
 const old=returnPoint;returnPoint=null
 if(old.data.live){
  follow(old.following);showLive(old.data,old.data.config.epoch+old.t,old.speed,old.data.objects[old.pick].id)
  return
 }
 display(old.data,old)
}
$('learned').onclick=async()=>{
 play(false)
 const req={root:root.operation?.request||root.config,depth,id:data.objects[pick].id}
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
 if(mode===b.dataset.mode&&!data?.config.preset){if(data?.event)$('undo').click();return}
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
$('overview').onclick=()=>{
 if(!root?.assessment||busy)return
 play(false)
 overview(root,modal)
}
$('review').onclick=()=>{
 if(!root?.assessment||busy)return
 play(false)
 review(root,modal,(segment,at,pair)=>{
  let scene=root
  for(let i=0;i<segment;i++)scene=scene.next
  depth=segment
  const first=scene.objects.findIndex(o=>o.id===pair?.source)
  const second=scene.objects.findIndex(o=>o.id===pair?.other)
  const h=pair&&second>=0?scene.hits.find(x=>x.i===second&&x.j===first||x.j===second&&x.i===first):null
  $('dialog').close()
  display(scene,{t:Math.min(at,scene.duration),pick:Math.max(0,first),hit:h,tab:'Passes',speed:'1×'})
  if(pair?.position&&!h)$('stamp').textContent=pair.other+' · '+pair.name+' · '+km(pair.km)
  $('sky').scrollIntoView({block:'nearest'})
 },download)
}
function contactTimeline(){
 play(false)
 modal('<h2>Simulated contacts</h2><p>Time since the start of this run · '+root.frame+
  ' · centre of mass at contact. Only resolved hard-body contacts are listed. Select a row to inspect the resulting cloud.</p>'+
  root.contacts.map(e=>'<button class="timeline" data-generation="'+e.generation+'"><b>'+e.parents.join(' + ')+
   ' · T + '+fmt(e.elapsed_s,3)+' s</b><span>'+fmt(e.altitude_km,2)+' km altitude · '+fmt(e.relative_m_s,2)+
   ' m/s · '+e.regime+' · '+e.resolved+' pieces</span><span>XYZ km · '+e.position_km.map(v=>fmt(v,3)).join(' / ')+
   '</span>'+(e.utc?'<span>'+new Date(e.utc).toISOString().slice(0,23).replace('T',' ')+' UTC</span>':'')+'</button>').join(''))
 for(const btn of $('content').querySelectorAll('.timeline')){
  btn.onclick=()=>{
   if(!prior)prior={data:root,t:0,pick:0,tab:'Evolution',speed:$('speed').value}
   depth=Number(btn.dataset.generation)
   let next=root
   for(let n=0;n<depth;n++)next=next.next
   $('dialog').close()
   display(next,{t:0,pick:0,speed:'1×',tab:'Release'})
  }
 }
}
function advanceContact(){
 if(!data.next||busy)return
 const speed=$('speed').value
 if(!prior)prior={data:root,t:0,pick:0,tab:'Evolution',speed}
 depth++
 display(data.next)
 if(root.demo?.event?.kind==='directed'){
  $('speed').value=speed==='10×'&&data.duration>600?'60×':speed
  return
 }
 $('speed').value=root.demo&&depth===1?'10×':speed
 if(root.demo)$('relative').click()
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

// One input path for manual observations, selected examples and file uploads.
const demoNames={entry:'Incoming meteoroid',flyby:'Meteoroid near miss',panel:'Detached solar panel',cone:'Directional fragmentation',orbit:'Custom satellite orbit',arrival:'Independent arrival',shift:'Changed orbit',descent:'Entry sensitivity',tank:'Fuel tank explosion · cascade'}
const uploadedDemos=new Map()
let demoSelection='entry'
$('library').onclick=()=>openInputs()
$('stateEditor').onclick=()=>{
 if(!data||busy)return
 play(false)
 const live=data.live&&data.visible.has(pick)
 const epoch=live?data.config.epoch+t:Date.now()/1000
 const v=live?state(data,t,pick):null
 openInputs({format:'odyssey/2',frame:'TEME',title:live?'Updated satellite state':'New state',
  epoch_utc:new Date(1000*epoch).toISOString(),kind:live?'update':'incoming',
  ...(live?{id:data.objects[pick].id}:{}),hours:1,screen_km:2,
  position_km:v?Array.from(v.slice(0,3)):null,velocity_km_s:v?Array.from(v.slice(3)):null})
}
function openInputs(manual=null){
 if(busy)return
 play(false)
 const old={mode,root,depth,data,pick,t,hit,tab,speed:$('speed').value,following,partner:$('partner').value}
 modal('<h2>Import & assess</h2><p>Use an observation, an event file or an example. Inputs are processed by the simulator. Use only data you can share with this instance.</p>'+
  select('demoChoice','Examples and session files',demoNames)+
  '<label id="demoDrop" for="demoFile">Choose or drop a file<input type="file" id="demoFile" accept=".json,.csv,.txt,.tle,.omm,.oem,.cdm,.kvn"></label>'+
  '<p>Odyssey JSON · TEME state CSV · TLE / OMM · TEME OEM · CDM review</p>'+
  '<div id="demoPreview" aria-live="polite"></div>'+
  '<form id="stateForm"></form>'+
  (old.data.live&&old.data.visible.has(old.pick)?'<button id="makeRelease" class="wide">Directed release template · '+old.data.objects[old.pick].id+'</button>':'')+
  '<details id="demoDetails"><summary>Inspect or edit input JSON</summary>'+
  '<textarea id="demoText" aria-label="Scenario JSON"></textarea><button id="applyDoc">Apply JSON</button></details>'+
  '<div id="scopeBox">'+select('opsScope','Screen against',{file:'File population only',live:'Live Earth + supplied population'})+
  '<div id="opsAssume">'+pair(num('opsMass','Other mass · kg',1000,50,50000,'any'),num('opsRadius','Other radius · m',.5,.01,10,'any'))+
  note('Assumed per catalogue object. Uses the displayed snapshot or the active feed. Epoch must be within eight days of its fetch time.')+'</div></div>'+
  '<div role="status" id="demoStatus"></div><button class="primary" id="demoRun">Run assessment →</button>'+
  '<div class="split"><button id="demoOrbit">Satellites only</button><button id="demoSave">Save JSON</button></div>')
 const choice=$('demoChoice'),file=$('demoFile'),drop=$('demoDrop'),status=$('demoStatus'),scope=$('opsScope'),form=$('stateForm')
 const actions=[$('demoRun'),$('demoOrbit'),$('demoSave')]
 let documentData=null,version=0
 const lock=on=>actions.forEach(b=>b.disabled=on)
 for(const [key,doc] of uploadedDemos)choice.add(new Option('File · '+doc.title,key))
 choice.value=demoSelection
 scope.onchange=()=>$('opsAssume').hidden=scope.value!=='live'
 function stateForm(doc){
  form.replaceChildren()
  if(doc.format!=='odyssey/2'||!['incoming','update','add'].includes(doc.kind))return
  const xyz=(key,label,values,limit)=>'<label>'+label+'</label><div class="triple">'+[0,1,2].map(i=>
   num(key+i,'XYZ'[i],Number.isFinite(values?.[i])?values[i]:'',-limit,limit,'any')).join('')+'</div>'
  const field=(key,label,value,min,max)=>num(key,label,Number.isFinite(value)?value:'',min,max,'any')
  form.innerHTML=select('opsKind','Observation',{incoming:'Independent arrival',add:'Add an object',update:'Replace an existing state'})+
   '<label id="opsID">Original ID<input type="text" id="opsIdent" maxlength="24"></label>'+
   pair(field('opsKg','Mass · kg',doc.mass_kg,.001,50000),field('opsArea','Area · m²',doc.area_m2,.000001,10000))+
   pair(field('opsR','Radius · m',doc.radius_m,.001,100),field('opsLimit','Screen · km',doc.screen_km??2,.01,150))+
   (doc.samples?note(doc.samples.length+' supplied samples · interpolated only within their window.'):
   '<label>UTC epoch<input type="text" id="opsUTC" required></label>'+
   xyz('opsP','TEME position · km',doc.position_km,100000)+xyz('opsV','TEME velocity · km/s',doc.velocity_km_s,90)+
   num('opsH','Hours',Number.isInteger(doc.hours)?doc.hours:1,1,24)+
   '<details><summary>Independent sensitivity inputs</summary>'+pair(field('opsPS','Position σ · m',doc.position_sigma_m??0,0,10000),
    field('opsVS','Velocity σ · m/s',doc.velocity_sigma_m_s??0,0,100))+'</details>')+
   note('Numerical state continuation or supplied arc. Updated IDs replace their original path for this run only. GP inputs initialize at their element epoch.')
  $('opsIdent').value=doc.id??''
  if($('opsUTC'))$('opsUTC').value=doc.epoch_utc
  $('opsKind').value=doc.kind
  $('opsKind').onchange=()=>{
   $('opsID').hidden=$('opsKind').value!=='update'
   $('opsIdent').required=!$('opsID').hidden
  }
  $('opsKind').onchange()
  form.onsubmit=e=>e.preventDefault()
 }
 function current(){
  const doc={...documentData}
  if($('opsKind')){
   if(!form.reportValidity())throw Error('Complete the physical inputs.')
   const value=id=>$(id).valueAsNumber
   doc.kind=$('opsKind').value
   if(doc.kind==='update')doc.id=$('opsIdent').value.trim()
   else delete doc.id
   Object.assign(doc,{mass_kg:value('opsKg'),area_m2:value('opsArea'),radius_m:value('opsR'),screen_km:value('opsLimit')})
   if(!doc.samples)Object.assign(doc,{position_km:[0,1,2].map(i=>value('opsP'+i)),
     velocity_km_s:[0,1,2].map(i=>value('opsV'+i)),epoch_utc:$('opsUTC').value.trim(),
     hours:value('opsH'),position_sigma_m:value('opsPS'),velocity_sigma_m_s:value('opsVS')})
  }
  return doc
 }
 async function preview(input=null,preset=null){
  const ticket=++version
  documentData=null;lock(true)
  status.textContent='Reading inputs…'
  $('demoPreview').textContent=$('demoText').value=''
  form.replaceChildren()
  try{
   let doc
   if(preset)doc=preset
   else if(input){
    if(input.size>60000)throw Error('Choose an input under 60 kB, not an exported trajectory.')
    const raw=(await input.text()).trim()
    if(raw.startsWith('{')||raw.startsWith('[')){
     doc=JSON.parse(raw)
     if(!doc?.format)doc=await api('/run',{mode:'import',text:raw})
    }else doc=await api('/run',{mode:'import',text:raw})
   }else if(uploadedDemos.has(choice.value))doc=uploadedDemos.get(choice.value)
   else{
    if(!Object.hasOwn(demoNames,choice.value))throw Error('Select a file.')
    const result=await fetch('./demos/'+choice.value+'.json')
    if(!result.ok)throw Error('Cannot open example.')
    doc=await result.json()
   }
   if(ticket!==version||!status.isConnected)return
   $('demoDetails').open=false
   const review=doc?.format==='cdm-review'
   $('scopeBox').hidden=$('demoDetails').hidden=review
   if(review){
    $('demoPreview').textContent='Reported CDM · '+doc.objects.join(' / ')+'\n'+doc.tca+' · '+doc.miss_m+' m\nReview only. No trajectory or probability was computed.'
    status.textContent=''
    return
   }
   if(!['odyssey/1','odyssey/2'].includes(doc?.format)||typeof doc.title!=='string')throw Error('Expected Odyssey JSON or a supported observation.')
   const lines=[doc.title,doc.epoch_utc+' · '+(doc.auto===false?'Screen only':'Auto contacts')]
   for(const s of doc.satellites||[])lines.push(s.id+' · '+s.mass_kg+' kg · '+(s.circular?s.circular.altitude_km+' km circular':'Cartesian XYZ'))
   const e=doc.event
   if(choice.value==='tank'&&!preset&&!input)lines.push('Fictional crossing orbits. A directional release represents the tank failure. Watch for two simulated impacts and 120 km crossings. No tank combustion or structural failure model.')
   if(e)lines.push(e.kind+' / '+e.target+' · '+e.mass_kg+' kg · '+String(e.frame).toUpperCase())
   if(doc.kind)lines.push(doc.kind+' · '+doc.frame+(doc.id?' · '+doc.id:''))
   $('demoPreview').textContent=lines.join('\n')
   $('demoText').value=JSON.stringify(doc,null,2)
   scope.value=doc.satellites?.length?'file':'live'
   scope.options[0].disabled=!doc.satellites?.length
   scope.onchange()
   stateForm(doc)
   if(input||preset){
    const key='upload-'+(uploadedDemos.size+1)
    uploadedDemos.set(key,doc);choice.add(new Option('File · '+doc.title,key));choice.value=key
   }
   documentData=doc;demoSelection=choice.value
   status.textContent=''
   $('demoOrbit').hidden=!e
   lock(false)
  }catch(err){
   if(ticket===version)status.textContent=err instanceof SyntaxError?'Invalid JSON. Check commas and quotation marks.':err.message
  }
 }
 $('demoText').oninput=()=>{lock(true);status.textContent='Apply edited JSON first.'}
 $('applyDoc').onclick=()=>{
  try{preview(null,JSON.parse($('demoText').value))}
  catch{status.textContent='Invalid JSON. Check commas and quotation marks.'}
 }
 choice.onchange=()=>preview()
 if($('makeRelease'))$('makeRelease').onclick=async()=>{
  const doc={format:'odyssey/2',kind:'directed',frame:'TEME',title:'Illustrative directional release',
   epoch_utc:new Date(1000*(old.data.config.epoch+old.t)).toISOString(),id:old.data.objects[old.pick].id,
   mass_kg:900,radius_m:2,energy_j:200000,fragment_cap:48,screen_km:2,hours:1,
   release:{frame:'rtn',mass_kg:95,direction:[0,1,.2],cone_deg:20,survivor_am:.008}}
  await preview(null,doc)
  $('demoDetails').open=true
  status.textContent='Example physical inputs only. Edit and apply JSON or save as a template.'
 }
 file.onchange=()=>{if(file.files[0])preview(file.files[0]);file.value=''}
 drop.ondragover=e=>{e.preventDefault();drop.classList.add('dragging')}
 drop.ondragleave=()=>drop.classList.remove('dragging')
 drop.ondrop=e=>{e.preventDefault();drop.classList.remove('dragging');if(!busy&&e.dataTransfer.files[0])preview(e.dataTransfer.files[0])}
 $('demoSave').onclick=()=>{
  try{download(current(),'odyssey-'+demoSelection,true)}catch(err){status.textContent=err.message}
 }
 async function launch(only){
  if(!documentData||busy)return
  busy=true;choice.disabled=file.disabled=true;lock(true)
  status.textContent='Validating and propagating…'
  try{
   const doc=current()
   const req={mode:'operations',document:doc,scope:scope.value,orbit_only:only}
   if(scope.value==='live'){
    req.neighbor_mass_kg=$('opsMass').valueAsNumber
    req.neighbor_radius_m=$('opsRadius').valueAsNumber
    if(old.data.live)req.snapshot=old.data.config.snapshot
   }
   const next=await api('/run',req)
   const base=!only&&doc.event?await api('/run',{...req,orbit_only:true}):null
   if(!status.isConnected||!$('dialog').open)return
   $('dialog').close()
   mode='fleet';controls()
   document.querySelectorAll('#modes button').forEach(b=>b.classList.toggle('on',b.dataset.mode==='fleet'))
   next.demo={...doc}
   if(only)delete next.demo.event
   prior=base?{data:base,t:0,pick:base.objects.findIndex(o=>o.id===doc.event.target),tab:'Evolution',hit:null,speed:'1×'}:old
   root=next;depth=0;returnPoint=null
   restartDemo()
  }catch(err){status.textContent=err.message}
  finally{busy=false;choice.disabled=file.disabled=false;lock(false)}
 }
 $('demoRun').onclick=()=>launch(false)
 $('demoOrbit').onclick=()=>launch(true)
 preview(null,manual)
}
function restartDemo(){
 if(!root?.demo)return
 play(false);depth=0
 display(root)
 $('speed').value=(root.demo.event?.kind||root.demo.kind)==='incoming'?'1×':'60×'
 if(root.chase)$('speed').value='10×'
 else if(root.event&&!root.event.operation)$('relative').click()
 $('sky').scrollIntoView({block:'nearest'})
 play(true)
}
$('restartDemo').onclick=()=>{if(!busy)restartDemo()}
