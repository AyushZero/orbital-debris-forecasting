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
 send('setComponentValue',{dataType:'json',value:{id:active.id,path:active.path,body:active.body}})
}
window.addEventListener('message',event=>{
 if(event.source!==window.parent||event.origin!==location.origin||event.data?.type!=='streamlit:render')return
 ready=true
 const {id,payload,status}=event.data.args
 if(active&&id===active.id){
  const request=active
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
