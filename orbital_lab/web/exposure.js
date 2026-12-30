// One study per displayed cohort. Switching tabs never changes its animation clock.
const studies=new WeakMap()
const names={shared:'Neural ODE',regression:'Regression',least_squares:'Fitted physics',sgp4:'SGP4',constant:'Constant drag',untrained:'Untrained ODE'}
const days=[30,90,180]
const $=id=>document.getElementById(id)
const short=v=>v==null?'—':v===0?'0':v<.0001?v.toExponential(2):v.toFixed(5)
const note=x=>'<p class="note">'+x+'</p>'
function choice(id,text,values){
 return '<label>'+text+'<select id="xp-'+id+'">'+Object.entries(values).map(([v,label])=>'<option value="'+v+'">'+label+'</option>').join('')+'</select></label>'
}
const numbers=(arr,unit)=>Object.fromEntries(arr.map(n=>[n,n+unit]))
export function planeFor(d){
 return studies.get(d)?.plane
}
export function exportStudy(d){
 const a=studies.get(d)
 return a?.result?{...a.result,selection:a.options}:undefined
}
export async function showExposure(d,box,api,download,draw,jump){
 const {parent,count,seed,day,model}=d.config
 if(!studies.has(d))studies.set(d,{options:{day:days.includes(day)?day:90,model,
   altitude:parent==='cosmos1408'?550:800,inc:82,node:0,phase:0,radius:150,scope:'common',weight:'plain'}})
 const a=studies.get(d),o=a.options
 box.innerHTML='<section id="exposure"><div role="status">Computing three horizons and six models…</div></section>'
 const view=$('exposure')
 try{
  if(!a.result){
   a.pending??=api('/exposure',{parent,count,seed})
   const result=await a.pending
   if(result.ids.length!==d.objects.length||result.ids.some((id,i)=>id!==d.objects[i].id)||result.artificial!==!!d.artificial)
    throw Error('Sample changed. Run the scenario again.')
   a.result=result
  }
 }catch(e){
  a.pending=null
  if(!view.isConnected)return
  view.textContent=e.message
  const b=document.createElement('button');b.className='wide';b.textContent='Retry forecast'
  b.onclick=()=>showExposure(d,box,api,download,draw,jump);view.append(b);return
 }
 if(!view.isConnected)return
 const result=a.result
 view.innerHTML='<div class="xp-title">'+(result.artificial?'Artificial sample':'Development sample')+' · '+result.ids.length+' fragments</div>'+
  '<div class="xp-days">'+days.map(h=>'<button data-day="'+h+'">'+h+' days</button>').join('')+'</div>'+
  '<div class="split">'+choice('altitude','Probe altitude',numbers([400,550,800,1000],' km'))+
  choice('inc','Inclination',numbers([53,82,98],'°'))+choice('node','Ascending node',numbers([0,45,90,135],'°'))+
  choice('phase','Probe phase',numbers([0,90,180,270],'°'))+choice('radius','Neighborhood',numbers(result.radii_km,' km'))+
  choice('model','Propagator',names)+choice('scope','Coverage',{common:'Same IDs',supported:'All valid'})+
  choice('weight','Weighting',{plain:'Unweighted',survival:'Survival proxy'})+'</div>'+
  '<div id="xp-body" aria-live="polite"></div><button class="wide" id="xp-view"></button><div class="split"><button id="xp-peak">Peak plane</button><button id="xp-export">Export study</button></div>'+
  (days.every(h=>result.horizons[h].remaining_paths)?'<details id="xp-weather"><summary>Survival scenarios</summary>'+
  '<table><tr><th>Day</th><th>Centered</th><th>Weather range</th></tr>'+days.map(day=>{
   const row=result.horizons[day],a=row.remaining_paths
   return '<tr><td>'+day+'</td><td>'+row.survival.reduce((x,y)=>x+y,0).toFixed(2)+'</td><td>'+Math.min(...a).toFixed(2)+' – '+Math.max(...a).toFixed(2)+'</td></tr>'
  }).join('')+'</table>'+note('Expected remaining fragments in the full selected sample. Centered uses sustained drag uncertainty. The seven historical weather paths show sensitivity, not a confidence interval. Only centered weights enter the optional exposure calculation.')+'</details>':'')+
  '<details id="xp-evidence"><summary>Development evidence</summary>'+note('Archived results across three event groups, separate from this sample. Lower mean absolute error is better. The fitted physics model was outside P1.')+
  '<table><tr><th>Model</th><th>Fixed</th><th>Mixed</th></tr>'+Object.entries(names).filter(([m])=>m!=='least_squares').map(([m,n])=>'<tr><td>'+n+'</td><td>'+result.evidence.mae[m+'_fixed'].toFixed(6)+'</td><td>'+result.evidence.mae[m+'_mixed'].toFixed(6)+'</td></tr>').join('')+
  '</table>'+note('90 and 180 days · 150 km · matched catalogue orbits within 6 h. Phase averaging improved all five methods. No consistent neural advantage.')+'</details>'
 const controls=[...view.querySelectorAll('select')]
 for(const el of controls)el.onchange=()=>{
  const k=el.id.slice(3)
  o[k]=typeof o[k]==='number'?+el.value:el.value
  update()
 }
 for(const b of view.querySelectorAll('[data-day]'))b.onclick=()=>{o.day=+b.dataset.day;update()}
 $('xp-export').onclick=()=>download(exportStudy(d),'odyssey-exposure-'+parent+'-'+seed)
 function update(){
  const h=result.horizons[o.day],j=result.radii_km.indexOf(o.radius)
  const i=result.probes.findIndex(p=>p[0]===o.altitude&&p[1]===o.inc&&p[2]===o.node&&p[3]===o.phase)
  a.plane=result.probes[i]
  if(!h.survival)o.weight='plain'
  for(const el of controls)el.value=o[el.id.slice(3)]
  $('xp-weight').disabled=!h.survival
  for(const b of view.querySelectorAll('[data-day]')){
   b.classList.toggle('on',+b.dataset.day===o.day)
   b.setAttribute('aria-pressed',String(+b.dataset.day===o.day))
  }
  const value=(m,k,index=i,entry=h)=>entry.models[m][o.scope]?.[k+(o.weight==='plain'?'':'_survival')]?.[index][j]??null
  const n=h.models[o.model],v=value(o.model,'mixed')
  const canAnimate=!['constant','untrained'].includes(o.model)
  $('xp-view').disabled=!canAnimate||!n.valid
  $('xp-view').textContent=canAnimate?'View '+names[o.model]+' · day '+o.day+' on globe':'Analysis control only'
  $('xp-view').onclick=()=>jump(d,o.day,o.model,next=>studies.set(next,a))
  const bars=days.map(x=>value(o.model,'mixed',i,result.horizons[x]))
  const max=Math.max(...bars,1e-15)
  $('xp-body').innerHTML='<div class="xp-metric"><span>Mixed · fragment-seconds</span><b>'+(v==null?'—':short(v*result.periods_s[i]))+'</b></div>'+
   days.map((x,k)=>'<div class="xp-bar"><span>'+x+' d</span><div><i style="width:'+100*bars[k]/max+'%"></i></div><span>'+short(bars[k])+'</span></div>').join('')+
   note('Bars show mean neighbors over one circular orbit. Mixed averages fragment phase. Fixed uses the forecast path. The dashed ring shows the probe plane only. Playback starts at day '+day+'.')+
   '<table id="xp-table"><tr><th>Model</th><th>Valid</th><th>Fixed</th><th>Mixed</th></tr>'+
   Object.entries(names).map(([m,label])=>'<tr class="'+(m===o.model?'xp-on':'')+'"><td>'+label+'</td><td>'+h.models[m].valid+'</td><td>'+short(value(m,'fixed'))+'</td><td>'+short(value(m,'mixed'))+'</td></tr>').join('')+'</table>'+
   note((o.scope==='common'?h.common+' IDs valid across all six models. ':'Different valid IDs per method. ')+n.excluded.length+' unsupported by '+names[o.model]+'. Missing arcs do not establish reentry. Exposure is not collision probability.')+
   (v==null?note('No supported sample. Try another horizon or coverage option.'):'')+
   (!h.survival?note('No aligned survival data for this sample.'):o.weight==='survival'?note('Sensitivity only. Estimated survival weights keep orbit geometry fixed. Excluded survival mass '+n.excluded_survival_mass.toFixed(2)+' fragments.'):'')+
   (o.day===30?note('At 30 days phase averaging can increase error. Compare both columns.'):'')+
   (o.radius===50?note('Sparse 50 km matches limit comparisons.'):'')
  const candidates=result.probes.map((p,k)=>({p,v:value(o.model,'mixed',k)})).filter(x=>x.v>0)
  const peak=candidates.sort((x,y)=>y.v-x.v)[0]
  $('xp-peak').disabled=!peak
  $('xp-peak').onclick=()=>{if(peak){[o.altitude,o.inc,o.node]=peak.p;update()}}
  draw()
 }
 update()
}
