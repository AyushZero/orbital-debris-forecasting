import coast from './coast.js'
const canvas=document.querySelector('#globe'),ctx=canvas.getContext('2d')
const footer=document.querySelector('.foot'),visibilityNote=document.querySelector('#visibilityNote')
const earth=document.createElement('canvas'),tex=document.createElement('canvas')
const TAU=Math.PI*2, R=6378.135
let yaw=.25,pitch=.36,zoom=1,drag=null,marks=[],dirty=true,lastFrame,texture,prev,previousSize
let trails=true,focus=false,mapped=false
const rad=Math.PI/180
function sphere(lon,lat){
 const c=Math.cos(lat*rad)
 return [c*Math.cos(lon*rad),c*Math.sin(lon*rad),Math.sin(lat*rad)]
}
const surface=Array.from({length:5200},(_,i)=>{
 const z=1-2*(i+.5)/5200,r=Math.sqrt(1-z*z),a=Math.PI*(3-Math.sqrt(5))*i
 return [r*Math.cos(a),r*Math.sin(a),z]
})
const land=coast.map(line=>line.map(([lon,lat])=>sphere(lon,lat)))
const parallels=[-60,-30,30,60].map(lat=>Array.from({length:181},(_,i)=>sphere(i*2,lat)))
const grid=parallels.concat(Array.from({length:12},(_,j)=>Array.from({length:91},(_,i)=>sphere(j*30,i*2-90))))
const equator=[Array.from({length:181},(_,i)=>sphere(i*2,0))]
function dotted(cx,cy,r,angle){
 const co=Math.cos(yaw-angle),so=Math.sin(yaw-angle),cp=Math.cos(pitch),sp=Math.sin(pitch)
 ctx.fillStyle='#000';ctx.beginPath();ctx.arc(cx,cy,r,0,TAU);ctx.fill()
 function stroke(lines,color,width){
  ctx.beginPath()
  for(const line of lines){
   let move=true
   for(const [x,y,z] of line){
    const l=co*x+so*y
    if(cp*l+sp*z<0){move=true;continue}
    const u=cx+r*(co*y-so*x),v=cy-r*(cp*z-sp*l)
    if(move)ctx.moveTo(u,v);else ctx.lineTo(u,v)
    move=false
   }
  }
  ctx.lineWidth=width;ctx.strokeStyle=color;ctx.stroke()
 }
 stroke(grid,'#1d2c35',.85);stroke(equator,'#3a5663',1)
 ctx.fillStyle='#cfdbe28c'
 for(const [x,y,z] of surface){
  const l=co*x+so*y
  if(cp*l+sp*z>=0)ctx.fillRect(cx+r*(co*y-so*x)-.65,cy-r*(cp*z-sp*l)-.65,1.3,1.3)
 }
 stroke(land,'#cfe8f2d0',1)
}
const img=new Image()
img.onload=()=>{
 tex.width=img.width;tex.height=img.height
 const c=tex.getContext('2d');c.drawImage(img,0,0)
 texture=c.getImageData(0,0,img.width,img.height).data;dirty=true
}
img.src='/earth.jpg'
let seed=374
function rand(){seed=seed*16807%2147483647;return seed/2147483647}
const stars=Array.from({length:620},()=>[rand(),rand(),rand(),rand()])
const clamp=(v,a,b)=>Math.min(b,Math.max(a,v))
function globe(size,angle){
 size=Math.min(840,Math.max(200,Math.round(size)))
 if(!dirty&&size===previousSize&&Math.abs(prev-angle)<.005)return
 dirty=false;previousSize=size;prev=angle
 earth.width=earth.height=size
 const c=earth.getContext('2d'),d=c.createImageData(size,size),a=d.data
 const cp=Math.cos(pitch),sp=Math.sin(pitch),w=tex.width,h=tex.height
 for(let j=0;j<size;j++){
  const y=1-(j+.5)*2/size
  for(let i=0;i<size;i++){
   const x=(i+.5)*2/size-1,zz=1-x*x-y*y
   if(zz<=0)continue
   const z=Math.sqrt(zz),lat=Math.asin(clamp(y*cp+z*sp,-1,1))
   const lon=Math.atan2(x,z*cp-y*sp)+yaw-angle
   const u=lon/TAU+.5,v=.5-lat/Math.PI
   const k=4*(Math.min(h-1,Math.floor(v*h))*w+Math.floor((u-Math.floor(u))*w))
   const light=Math.max(0,-.56*x+.55*y+.62*z)
   const br=.24+.89*light,limb=(1-z)**3*(.36+.64*light),px=(j*size+i)*4
   const r=texture?texture[k]:10,g=texture?texture[k+1]:65,b=texture?texture[k+2]:120
   const land=g>b*.88&&r>b*.65
   a[px]=6+br*(land?r*.84:r*.54)+limb*67
   a[px+1]=15+br*(land?g*1.04:g*.88)+limb*153
   a[px+2]=32+br*(land?b*1.03+22:b*1.08)+limb*240
   a[px+3]=255
  }
 }
 c.putImageData(d,0,0)
}
export function state(data,t,i){
 const last=data.live?data.duration/data.step:data.states.length-1
 const f=clamp(t/data.step,0,last),k=Math.floor(f)
 const dt=k===last-1&&data.last_step?data.last_step:data.step
 const u=clamp((t-k*data.step)/dt,0,1)
 const base=data.live?(k*data.objects.length+i)*6:0
 const end=data.live?base+data.objects.length*6:0
 const a=data.live?data.buffer.subarray(base,base+6):data.states[k][i]
 const b=data.live?(k===last?null:data.buffer.subarray(end,end+6)):data.states[k+1]?.[i]
 if(data.live&&(!Number.isFinite(a[0])||(u&&b&&!Number.isFinite(b[0]))))return null
 if(!a||!b||!u)return a
 const s=[]
 for(let j=0;j<3;j++){
  const d=b[j]-a[j],v=a[j+3]*dt,w=b[j+3]*dt
  const c=3*d-2*v-w,e=v+w-2*d
  s[j]=a[j]+u*(v+u*(c+e*u))
  s[j+3]=(v+u*(2*c+3*e*u))/dt
 }
 return s
}
// Object-centred perspective. Camera offset is expressed in local up/east/north.
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
const unit=v=>{const n=Math.hypot(...v);return v.map(x=>x/n)}
let azimuth=0,tilt=1.06,range=R*.5,relative=false,relativeZoom=1
const skyBuffer=document.createElement('canvas')
function chaseCamera(body,W,H,angle){
 const target=Array.from(body.slice(0,3)),up=unit(target)
 const east=Math.hypot(up[0],up[1])<1e-6?[0,1,0]:unit([-up[1],up[0],0])
 const north=cross(up,east)
 const back=up.map((x,i)=>x*Math.cos(tilt)+Math.sin(tilt)*(east[i]*Math.sin(azimuth)+north[i]*Math.cos(azimuth)))
 const right=unit(cross(north,back)),vertical=cross(back,right)
 const eye=target.map((x,i)=>x+range*back[i])
 const focal=Math.min(H,W*1.4)*1.1,eye2=dot(eye,eye),clearance=eye2-R*R
 const cx=W/2,cy=H/2
 function project(p,surfacePoint=false){
  const x=p[0]-target[0],y=p[1]-target[1],z=p[2]-target[2]
  const depth=range-x*back[0]-y*back[1]-z*back[2]
  if(depth<=range*1e-5)return null
  // Test the finite line of sight against the Earth, not an infinite ray.
  if(surfacePoint){
   if(dot(eye,p)<R*R)return null
  }else{
   const dx=p[0]-eye[0],dy=p[1]-eye[1],dz=p[2]-eye[2]
   const toward=-(dx*eye[0]+dy*eye[1]+dz*eye[2]),len2=dx*dx+dy*dy+dz*dz
   if(toward>0&&toward<len2&&toward*toward>clearance*len2)return null
  }
  return [cx+focal*(x*right[0]+y*right[1]+z*right[2])/depth,
   cy-focal*(x*vertical[0]+y*vertical[1]+z*vertical[2])/depth,-depth]
 }
 // Trace only the visible viewport. Cost is independent of camera distance.
 const ratio=Math.min(1,(mapped?720:580)/Math.max(W,H))
 const w=Math.max(1,Math.round(W*ratio)),h=Math.max(1,Math.round(H*ratio))
 if(skyBuffer.width!==w||skyBuffer.height!==h){skyBuffer.width=w;skyBuffer.height=h}
 const layer=skyBuffer.getContext('2d'),pixels=layer.createImageData(w,h),a=pixels.data
 for(let j=0;j<h;j++){
  const v=(cy-(j+.5)*H/h)/focal
  for(let i=0;i<w;i++){
   const u=((i+.5)*W/w-cx)/focal
   const x=u*right[0]+v*vertical[0]-back[0],y=u*right[1]+v*vertical[1]-back[1],z=u*right[2]+v*vertical[2]-back[2]
   const B=-(eye[0]*x+eye[1]*y+eye[2]*z),disc=B*B-(1+u*u+v*v)*clearance
   if(B<=0||disc<0)continue
   const s=clearance/(B+Math.sqrt(disc)),k=4*(j*w+i)
   const limb=Math.pow(1-Math.min(1,Math.sqrt(disc/(1+u*u+v*v))/R),3)
   if(mapped&&texture){
    const lon=(Math.atan2(eye[1]+s*y,eye[0]+s*x)-angle)/TAU+.5
    const lat=.5-Math.asin(clamp((eye[2]+s*z)/R,-1,1))/Math.PI
    const q=4*(Math.min(tex.height-1,Math.floor(lat*tex.height))*tex.width+Math.floor((lon-Math.floor(lon))*tex.width))
    a[k]=texture[q]*.78+limb*60;a[k+1]=texture[q+1]*.88+limb*132;a[k+2]=texture[q+2]+limb*195
   }else{
    a[k]=3+limb*14;a[k+1]=10+limb*47;a[k+2]=15+limb*64
   }
   a[k+3]=255
  }
 }
 layer.putImageData(pixels,0,0);ctx.drawImage(skyBuffer,0,0,W,H)
 if(!mapped){
  const ca=Math.cos(angle),sa=Math.sin(angle)
  const ground=([x,y,z])=>project([R*(ca*x-sa*y),R*(sa*x+ca*y),R*z],true)
  for(const lines of [grid,equator,land]){
   ctx.beginPath()
   for(const line of lines){
    let start=true
    for(const v of line){
     const p=ground(v)
     if(!p){start=true;continue}
     if(start)ctx.moveTo(p[0],p[1]);else ctx.lineTo(p[0],p[1])
     start=false
    }
   }
   ctx.strokeStyle=lines===land?'#b9d6dfbb':'#233d49';ctx.lineWidth=1;ctx.stroke()
  }
  ctx.fillStyle='#cfdbe28c'
  for(const v of surface){
   const p=ground(v)
   if(p)ctx.fillRect(p[0],p[1],1.4,1.4)
  }
 }
 return project
}
function cameraButtons(){
 for(const [name,on] of [['focus',focus],['relative',relative]]){
  const b=document.getElementById(name)
  b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on))
 }
}
function readout(text){
 const node=document.getElementById('cameraScale')
 if(node.textContent!==text){node.textContent=text;node.hidden=!text}
}

let shiftX=0,shiftY=0
export function orient(d,i,t,tracking=false){
 const v=state(d,t,i)
 if(!v)return
 if(!tracking){shiftX=shiftY=0}
 if(!tracking&&(d.live||d.event?.hypothetical))zoom=Math.min(zoom,1.5*R/Math.hypot(v[0],v[1],v[2]))
 const framing=Math.min(1,1/zoom)
 yaw=Math.atan2(v[1],v[0])-.48*framing
 pitch=Math.asin(clamp(v[2]/Math.hypot(...v.slice(0,3)),-1,1))-.18*framing
 pitch=clamp(pitch,-1.5,1.5);dirty=true
}
export function reset(){yaw=.25;pitch=.36;zoom=1;focus=relative=false;shiftX=shiftY=azimuth=0;tilt=1.06;range=R*.5;relativeZoom=1;dirty=true;cameraButtons()}
function label(x,y,text,color,W,H,left=false){
 ctx.font='bold 11px Consolas,monospace'
 const len=ctx.measureText(text).width+16,px=clamp(left?x-20-len:x+20,4,W-len-4),py=clamp(y-27,14,H-25)
 ctx.strokeStyle=color;ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(px+(left?len-3:3),py+8);ctx.stroke()
 ctx.fillStyle='#020304ee';ctx.beginPath();ctx.rect(px,py-9,len,22);ctx.fill();ctx.stroke()
 ctx.fillStyle=color;ctx.fillText(text,px+8,py+6)
}
export function render(data,t,selected,hit,probe=null){
 lastFrame=[data,t,selected,hit,probe]
 const W=canvas.clientWidth,H=canvas.clientHeight,dpr=Math.min(devicePixelRatio||1,2)
 if(canvas.width!==Math.round(W*dpr)||canvas.height!==Math.round(H*dpr)){
  canvas.width=Math.round(W*dpr);canvas.height=Math.round(H*dpr)
 }
 ctx.setTransform(dpr,0,0,dpr,0,0);ctx.clearRect(0,0,W,H)
 if(mapped)for(const [x,y,r,o] of stars){ctx.fillStyle='rgba(193,221,255,'+(.08+o*.55)+')';ctx.fillRect(x*W,y*H,r*1.45+.3,r*1.45+.3)}
 if(!data)return
 const floor=footer.offsetTop-12
 const cx=W/2+(relative||focus?0:shiftX*W),cy=H*.49+(relative||focus?0:shiftY*H),r=Math.min(W*.39,H*.345)*zoom
 const cp=Math.cos(pitch),sp=Math.sin(pitch),co=Math.cos(yaw),so=Math.sin(yaw)
 const points=data.objects.map((_,i)=>data.live&&!data.visible.has(i)?null:state(data,t,i))
 const near=relative&&points[selected]
 const chase=focus&&points[selected]?chaseCamera(points[selected],W,H,data.rotation+t*7.292115e-5):null
 readout(chase?'PINNED · '+(range<1?(range*1000).toFixed(1)+' m':range.toFixed(1)+' km'):(focus?'No valid state':near?'RELATIVE':zoom.toFixed(1)+'×'))
 const center=near?points[selected]:[0,0,0]
 let scale=r/R
 if(near){
  let extent=hit&&points[hit.i]&&points[hit.j]?Math.hypot(...points[hit.i].slice(0,3).map((x,k)=>x-points[hit.j][k])):200
  if(data.event&&!hit&&selected<data.release.law.resolved){
   const ranges=points.slice(0,data.release.law.resolved).filter(Boolean).map(p=>Math.hypot(p[0]-center[0],p[1]-center[1],p[2]-center[2])).sort((a,b)=>a-b)
   extent=Math.max(25,ranges[Math.floor(.9*ranges.length)])
   if(data.reference>0&&points[data.reference]){
    const distance=Math.hypot(...points[data.reference].slice(0,3).map((x,k)=>x-center[k]))
    extent=data.config.kind==='detach'?Math.max(.3,distance):Math.max(2,Math.min(50,distance+5))
   }
  }
  scale=Math.min(W,H)*.29*relativeZoom/Math.max(.002,extent)
  ctx.strokeStyle='#223348';ctx.lineWidth=.7;ctx.beginPath()
  for(let i=-15;i<=15;i++){ctx.moveTo(cx+i*50,0);ctx.lineTo(cx+i*50,H);ctx.moveTo(0,cy+i*50);ctx.lineTo(W,cy+i*50)}
  ctx.stroke()
  const span=100/scale
  ctx.fillStyle='#d4edff';ctx.font='11px Consolas,monospace';ctx.fillText('Relative view  ·  '+(span<1?(span*1000).toPrecision(3)+' m':span.toPrecision(3)+' km'),20,floor-9)
  ctx.fillRect(20,floor,100,2)
 }else if(!chase&&!mapped){
  dotted(cx,cy,r,data.rotation+t*7.292115e-5)
 }else if(!chase){
  globe(2*r*dpr,data.rotation+t*7.292115e-5)
  ctx.shadowBlur=40*dpr;ctx.shadowColor='#2069c288'
  ctx.drawImage(earth,cx-r,cy-r,r*2,r*2);ctx.shadowBlur=0
  ctx.beginPath();ctx.arc(cx,cy,r,0,TAU);ctx.lineWidth=1.4;ctx.strokeStyle='#76cfffaa';ctx.stroke()
 }
 function project(p){
  if(chase)return chase(p)
  const x=p[0]-center[0],y=p[1]-center[1],z=p[2]-center[2]
  const l=co*x+so*y,e=-so*x+co*y,n=cp*z-sp*l,front=cp*l+sp*z
  if(!near&&front<0&&e*e+n*n<R*R)return null
  return [cx+scale*e,cy-scale*n,front]
 }
 if(data.baseline){
  ctx.beginPath();ctx.strokeStyle='#b8a0ff';ctx.setLineDash([5,4])
  let start=true
  for(const s of data.baseline){
   const p=s&&project(s)
   if(!p){start=true;continue}
   if(start)ctx.moveTo(p[0],p[1]);else ctx.lineTo(p[0],p[1])
   start=false
  }
  ctx.stroke();ctx.setLineDash([])
 }
 if(!near&&data.flags){
  ctx.strokeStyle='#ff9c4a';ctx.lineWidth=1.3
  for(const flag of data.flags){
   const p=project(flag.position)
   if(!p)continue
   const [x,y]=p
   ctx.beginPath();ctx.arc(x,y,5,0,TAU);ctx.stroke()
   if(Math.abs(t-flag.t)<.02)label(x,y,flag.other,'#ffae66',W,floor,x<cx)
  }
 }
 const alert=new Set(hit?[hit.i,hit.j]:[])
 if(!hit&&data.chase?.piece===selected)alert.add(data.chase.target)
 const color=i=>alert.has(i)?'#ff7a45':i===selected?'#7fe3ff':data.objects[i].kick!=null?'#ff996e':'#ffffff'
 // Draw only elapsed motion in the translating, non-rotating fragment frame.
 function plume(originIndex,x0,y0,factor){
  function offset(p,q){
   const x=p[0]-q[0],y=p[1]-q[1],z=p[2]-q[2]
   return [x0+factor*(co*y-so*x),y0-factor*(cp*z-sp*(co*x+so*y))]
  }
  const past=[]
  if(trails)for(let k=0;k<12;k++){
   const at=t-Math.min(t,300)*(12-k)/12
   past.push([at,state(data,at,originIndex)])
  }
  for(let i=0;i<data.release.law.resolved;i++){
   if(!points[i])continue
   const [x,y]=offset(points[i],points[originIndex])
   if(trails){
    ctx.beginPath()
    for(const [at,ref] of past){
     const p=state(data,at,i)
     if(p&&ref)ctx.lineTo(...offset(p,ref))
    }
    ctx.lineTo(x,y);ctx.strokeStyle='#ff965661';ctx.lineWidth=1;ctx.stroke()
   }
   if(!near){ctx.fillStyle=color(i);ctx.fillRect(x-1.5,y-1.5,3,3)}
  }
 }
 if(near&&data.event&&!hit&&selected<data.release.law.resolved)plume(selected,cx,cy,scale)
 // Trail geometry is sampled directly from each propagated arc, with Earth occultation.
 if(probe&&!near){
  const [height,inc,node]=probe,i=inc*Math.PI/180,o=node*Math.PI/180,rad=6378.135+height
  ctx.save();ctx.beginPath();ctx.setLineDash([5,5]);ctx.strokeStyle='#c1abff';ctx.lineWidth=1.4
  let move=true
  for(let n=0;n<=360;n++){
   const u=n*Math.PI/180,x=rad*Math.cos(u),y=rad*Math.sin(u)
   const xy=project([x*Math.cos(o)-y*Math.cos(i)*Math.sin(o),x*Math.sin(o)+y*Math.cos(i)*Math.cos(o),y*Math.sin(i)])
   if(!xy){move=true;continue}
   if(move)ctx.moveTo(xy[0],xy[1]);else ctx.lineTo(xy[0],xy[1])
   move=false
  }
  ctx.stroke();ctx.restore()
 }
 if(trails&&!near&&data.live){
  for(const [id,line] of Object.entries(data.traces)){
   const i=data.ids.get(id)
   if(!data.visible.has(i)||(!data.faint.has(id)&&i!==selected))continue
   const hot=i===selected
   ctx.beginPath();let move=true
   for(const p of line){
    const xy=project(p)
    if(!xy){move=true;continue}
    if(move)ctx.moveTo(xy[0],xy[1]);else ctx.lineTo(xy[0],xy[1])
    move=false
   }
   ctx.lineWidth=hot?1.4:.85;ctx.strokeStyle=hot?'#7fe3ffe6':'#b6e5ff40';ctx.stroke()
  }
 }
 if(trails&&!near&&!data.live){
  for(let i=0;i<points.length;i++){
   if(!points[i])continue
   const hot=i===selected||alert.has(i)
   if(!hot&&!data.event&&i%Math.ceil(points.length/12))continue
   const span=hot?9600:7200
   ctx.beginPath();let move=true
   const lo=Math.max(0,Math.floor((t-span*.6)/data.step)),hi=data.event&&i<data.release.law.resolved?Math.floor(t/data.step):Math.min(data.states.length-1,Math.ceil((t+span*.4)/data.step))
   for(let k=lo;k<=hi;k++){
    const pos=data.states[k][i],xy=pos&&project(pos)
    if(!xy){move=true;continue}
    if(move)ctx.moveTo(xy[0],xy[1]);else ctx.lineTo(xy[0],xy[1]);move=false
   }
   ctx.strokeStyle=color(i);ctx.globalAlpha=hot?.94:data.event?Math.min(.12,3/points.length):.16
   ctx.lineWidth=hot?1.6:.8;ctx.stroke();ctx.globalAlpha=1
  }
 }
 marks=[]
 points.forEach((p,i)=>{const xy=p&&project(p);if(xy&&xy[0]>-10&&xy[0]<W+10&&xy[1]>-10&&xy[1]<H+10)marks.push([...xy,i])})
 if(!data.live)marks.sort((a,b)=>a[2]-b[2])
 if(hit&&points[hit.i]&&points[hit.j]){
  const a=project(points[hit.i]),b=project(points[hit.j])
  if(a&&b){ctx.setLineDash([4,5]);ctx.lineWidth=1.2;ctx.strokeStyle='#ffbd63';ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.stroke();ctx.setLineDash([])}
 }
 if(data.live){
  ctx.fillStyle=marks.length>1200?'#c5dceba0':'#eef9ff'
  const size=marks.length>1200?1.25:2.5
  for(const p of marks)ctx.fillRect(p[0]-size/2,p[1]-size/2,size,size)
 }
 for(const [x,y,z,i] of marks){
  if(data.live&&i!==selected)continue
  const hot=i===selected||alert.has(i)
  ctx.fillStyle=color(i);ctx.shadowColor=color(i);ctx.shadowBlur=hot?10:2;ctx.beginPath();ctx.arc(x,y,hot?3.5:1.8,0,TAU);ctx.fill();ctx.shadowBlur=0
  if(hot){ctx.strokeStyle=color(i);ctx.beginPath();ctx.arc(x,y,8,0,TAU);ctx.stroke()}
 }
 const mark=marks.find(m=>m[3]===selected)
 const other=hit||data.chase?.piece===selected?marks.find(m=>m[3]!==selected&&alert.has(m[3])):
  near&&data.reference>0&&selected===0&&marks.find(m=>m[3]===data.reference)
 if(other&&!hit)label(other[0],other[1],data.objects[other[3]].id,'#ffbc76',W,floor,other[0]<cx)
 if(mark)label(mark[0],mark[1],data.objects[selected].name?.slice(0,22)||data.objects[selected].id,color(selected),W,floor,other&&other[0]>mark[0])
 const notice=mark?'':!points[selected]?'Selected object outside model domain':project(points[selected])?'Selected object outside view':'Selected object behind Earth'
 if(visibilityNote.textContent!==notice){
  visibilityNote.textContent=notice
  visibilityNote.hidden=!notice
 }
 if(data.event&&!near){
  const cloud=points.slice(0,data.release.law.resolved)
  const ref=selected<cloud.length&&points[selected]?selected:cloud.findIndex(Boolean)
  if(ref<0)return
  const size=Math.min(268,W*.34,H*.32),x=W-size-15,y=floor-size
  const radii=cloud.filter(Boolean).map(p=>Math.hypot(...p.slice(0,3).map((v,i)=>v-cloud[ref][i]))).sort((a,b)=>a-b)
  const span=Math.max(25,2.5*radii[Math.floor(.95*radii.length)])
  ctx.save();ctx.beginPath();ctx.rect(x,y,size,size);ctx.clip()
  ctx.fillStyle='#020608ef';ctx.fillRect(x,y,size,size);ctx.strokeStyle='#456470';ctx.stroke()
  ctx.strokeStyle='#1f323a';ctx.beginPath()
  for(let j=1;j<8;j++){
   const v=j*size/8
   ctx.moveTo(x+v,y);ctx.lineTo(x+v,y+size);ctx.moveTo(x,y+v);ctx.lineTo(x+size,y+v)
  }
  ctx.stroke()
  plume(ref,x+size/2,y+size/2,size/span)
  ctx.font='10px Consolas,monospace';ctx.fillStyle='#d9e5eb'
  ctx.fillText('REL · '+data.objects[ref].id,x+7,y+14)
  ctx.fillText(span.toFixed(1)+' km wide',x+7,y+size-7)
  ctx.restore()
  marks=marks.filter(([a,b])=>a<x||a>x+size||b<y||b>y+size)
 }
}
function update(){if(lastFrame)render(...lastFrame)}
document.querySelector('#texture').onclick=e=>{mapped=!mapped;e.currentTarget.classList.toggle('on',mapped);dirty=true;update()}
const fingers=new Map()
const distance=()=>Math.hypot(...Array.from(fingers.values()).reduce((a,b)=>[a[0]-b[0],a[1]-b[1]]))
canvas.onpointerdown=e=>{
 canvas.setPointerCapture(e.pointerId);fingers.set(e.pointerId,[e.clientX,e.clientY])
 drag=fingers.size===1?[e.clientX,e.clientY,focus?azimuth:yaw,focus?tilt:pitch]:null
}
canvas.onpointermove=e=>{
 if(fingers.has(e.pointerId)){
  const before=fingers.size===2?distance():0
  fingers.set(e.pointerId,[e.clientX,e.clientY])
  if(before){
   const [a,b]=fingers.values(),rect=canvas.getBoundingClientRect()
   adjust(distance()/before,((a[0]+b[0])/2-rect.left)/rect.width-.5,((a[1]+b[1])/2-rect.top)/rect.height-.49)
  }
 }
 if(!drag)return
 const dx=e.clientX-drag[0],dy=e.clientY-drag[1]
 if(focus){
  azimuth=drag[2]-dx*.006
  tilt=clamp(drag[3]-dy*.006,.05,1.52)
 }else{
  const rate=.007/Math.max(1,relative?relativeZoom:zoom)
  yaw=drag[2]-dx*rate;pitch=clamp(drag[3]+dy*rate,-1.57,1.57)
 }
 dirty=true;update()
}
canvas.onpointerup=e=>{
 fingers.delete(e.pointerId)
 if(drag&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5){
  const box=canvas.getBoundingClientRect()
  const closest=marks.map(([x,y,z,i])=>[Math.hypot(x-e.clientX+box.left,y-e.clientY+box.top),i]).sort((a,b)=>a[0]-b[0])[0]
  if(closest&&closest[0]<15){const p=document.querySelector('#pick');if(!p.querySelector('option[value="'+closest[1]+'"]'))p.add(new Option('',closest[1]));p.value=closest[1];p.dispatchEvent(new Event('change'))}
 }
 drag=null
}
canvas.onpointercancel=e=>{drag=null;fingers.delete(e.pointerId)}
function adjust(s,x,y){
 if(!Number.isFinite(s)||s<=0)return
 if(focus)range=clamp(range/s,.01,12*R)
 else if(relative)relativeZoom=clamp(relativeZoom*s,.02,128)
 else{
  if(x==null){
   const mark=lastFrame&&marks.find(m=>m[3]===lastFrame[2])
   x=mark?mark[0]/canvas.clientWidth-.5:0
   y=mark?mark[1]/canvas.clientHeight-.49:0
  }
  const next=clamp(zoom*s,.04,64),ratio=next/zoom
  const limit=Math.max(0,next-1)*.49
  shiftX=clamp(x+(shiftX-x)*ratio,-limit,limit)
  shiftY=clamp(y+(shiftY-y)*ratio,-limit,limit)
  zoom=next
 }
 update()
}
canvas.onwheel=e=>{
 e.preventDefault()
 const delta=e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?canvas.clientHeight:1)
 adjust(Math.exp(clamp(-delta*.0018,-1,1)),e.offsetX/canvas.clientWidth-.5,e.offsetY/canvas.clientHeight-.49)
}
document.querySelector('#in').onclick=()=>adjust(1.2)
document.querySelector('#out').onclick=()=>adjust(1/1.2)
document.querySelector('#home').onclick=()=>{reset();update()}
document.querySelector('#trails').onclick=e=>{trails=!trails;e.currentTarget.classList.toggle('on',trails);update()}
document.querySelector('#focus').onclick=()=>{
 focus=!focus;relative=false;cameraButtons()
 if(!focus&&lastFrame){zoom=1;orient(lastFrame[0],lastFrame[2],lastFrame[1])}
 update()
}
document.querySelector('#relative').onclick=()=>{
 relative=!relative;focus=false;relativeZoom=1;cameraButtons();update()
}
new ResizeObserver(update).observe(canvas)
img.addEventListener('load',update)
