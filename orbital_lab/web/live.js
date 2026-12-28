import {state} from './globe.js'
const $=id=>document.getElementById(id)
export async function windowAt(epoch){
 const res=await fetch('/live',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(epoch==null?{}:{epoch})})
 if(!res.ok)throw Error((await res.json()).error)
 const raw=await res.arrayBuffer(),n=new DataView(raw).getUint32(0,true)
 const d=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,n)))
 d.buffer=new Float32Array(raw,n+4)
 d.faint=new Set(Object.keys(d.traces))
 d.ids=new Map(d.objects.map((o,i)=>[o.id,i]))
 return d
}
export function choices(d,preferred){
 const q=$('lookup').value.trim().toUpperCase(),group=$('group').value
 const tests={all:()=>true,iss:o=>o.id==='25544',starlink:o=>o.name.includes('STARLINK'),
   gps:o=>/NAVSTAR|GPS /.test(o.name),india:o=>o.india}
 d.visible=new Set()
 let exact
 d.objects.forEach((o,i)=>{
  if(!tests[group](o))return
  if(!q||o.id.includes(q)||o.name.toUpperCase().includes(q)){
   d.visible.add(i)
   if(o.id===q||o.name.toUpperCase()===q)exact=i
  }
 })
 const selected=exact??(d.visible.has(preferred)?preferred:d.visible.values().next().value)
 const select=$('pick')
 select.replaceChildren()
 let count=0
 for(const i of d.visible){
  if(count++>=150)break
  const o=d.objects[i];select.add(new Option(o.id+' · '+o.name,i))
 }
 if(selected!=null){
  if(!select.querySelector('option[value="'+selected+'"]')){
   const o=d.objects[selected];select.add(new Option(o.id+' · '+o.name,selected))
  }
  select.value=selected
 }
 $('trigger').hidden=selected==null
 $('next').disabled=selected==null
 $('freshness').textContent=(selected==null?'No matches. ':d.visible.size.toLocaleString()+' matching · ')+
   'CelesTrak · fetched '+new Date(d.fetched*1000).toISOString().slice(0,16).replace('T',' ')+' UTC'+
   (d.warning?' · Cached, refresh unavailable':'')
 return selected
}
export function separation(d,t,i,j){
 const a=state(d,t,i),b=state(d,t,j)
 return a&&b?Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]):Infinity
}
export function partners(d,t,pick,keep=''){
 const a=state(d,t,pick),select=$('partner')
 select.replaceChildren(new Option('Synthetic · equal speed',''))
 if(!a)return
 const near=[]
 for(let i=0;i<d.objects.length;i++){
  if(i===pick)continue
  const b=state(d,t,i)
  if(!b||Math.hypot(a[3]-b[3],a[4]-b[4],a[5]-b[5])<=1e-6)continue
  const km=Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2])
  if(km>1e-6)near.push([km,i])
 }
 near.sort((x,y)=>x[0]-y[0])
 const list=near.slice(0,30)
 const pinned=keep&&near.find(([,i])=>d.objects[i].id===keep)
 if(pinned&&!list.includes(pinned))list.push(pinned)
 for(const [km,i] of list){
  const o=d.objects[i]
  select.add(new Option(o.name+' · '+o.id+' · '+km.toFixed(1)+' km',o.id))
 }
 if(pinned)select.value=keep
}
export async function traces(d,pick,redraw){
 const selected=d.objects[pick].id
 const wanted=[selected]
 if(d.visible.size<d.objects.length){
  d.faint=new Set()
  let i=0
  for(const j of d.visible){
   if(i++%Math.ceil(d.visible.size/9)===0){
    const id=d.objects[j].id
    d.faint.add(id)
    if(id!==selected)wanted.push(id)
   }
  }
 }else d.faint=new Set(Object.keys(d.traces).slice(0,17))
 const visible=d.visible
 for(const id of wanted){
  if(visible!==d.visible)break
  if(d.traces[id])continue
  try{
   const res=await fetch('/orbit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({source:d.config,id})})
   if(res.ok){d.traces[id]=await res.json();redraw()}
  }catch{break}
 }
}
