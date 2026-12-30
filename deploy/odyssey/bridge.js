// Streamlit component protocol. Only send one calculation at a time per tab.
const pending=[]
let ready=false, active=null, serial=0
const prefix=crypto.randomUUID()
function send(type,fields){
 window.parent.postMessage({isStreamlitMessage:true,type:'streamlit:'+type,...fields},location.origin)
}
function pump(){
 if(!ready||active||!pending.length)return
 active=pending.shift()
 transmit(active,0)
}
// A dropped component reply must not permanently block subsequent operations.
function transmit(request,attempt){
 const {id,path,body}=request
 send('setComponentValue',{dataType:'json',value:{id,path,body,attempt}})
 request.timer=setTimeout(()=>{
  if(active!==request)return
  if(attempt<2)return transmit(request,attempt+1)
  active=null
  request.resolve(Response.json({error:'Cloud calculation timed out. Please retry.'},{status:504}))
  pump()
 },45000)
}
window.addEventListener('message',event=>{
 if(event.source!==window.parent||event.origin!==location.origin||event.data?.type!=='streamlit:render')return
 ready=true
 const {id,payload,status}=event.data.args
 if(active&&id===active.id){
  const request=active
  clearTimeout(request.timer)
  active=null
  const bytes=payload instanceof Uint8Array?payload:new Uint8Array(payload)
  request.resolve(new Response(bytes,{status}))
 }
 pump()
})
const normalFetch=window.fetch.bind(window)
window.fetch=(path,options)=>{
 if(!['/run','/live','/orbit','/sensitivity','/forecast','/reconstruct','/exposure'].includes(path))return normalFetch(path,options)
 return new Promise(resolve=>{
  pending.push({id:prefix+'-'+(++serial),path,body:options.body,resolve})
  pump()
 })
}
send('componentReady',{apiVersion:1})
send('setFrameHeight',{height:810})
