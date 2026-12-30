const assert=require('node:assert/strict')
const vm=require('node:vm')
const fs=require('node:fs')
const messages=[]
let receive,timer
const location={origin:'https://example.test'}
const window={parent:{postMessage:m=>messages.push(m)},addEventListener:(_,fn)=>receive=fn,fetch:()=>{}}
const render=args=>receive({source:window.parent,origin:location.origin,data:{type:'streamlit:render',args}})
vm.runInNewContext(fs.readFileSync(__dirname+'/bridge.js','utf8'),{
 window,location,crypto:require('node:crypto'),Response,Uint8Array,
 setTimeout:fn=>{timer=fn;return 1},clearTimeout:()=>{timer=null}
})
;(async()=>{
 render({})
 const request=()=>window.fetch('/run',{body:'{}'})
 const first=request(),second=request(),third=request()
 const id=messages.at(-1).value.id
 timer()
 assert.equal(messages.at(-1).value.id,id)
 assert.equal(messages.at(-1).value.attempt,1)
 const reply=id=>render({id,status:200,payload:[49]})
 reply(id)
 assert.equal(await (await first).json(),1)
 const next=messages.at(-1).value.id
 assert.notEqual(next,id)
 reply(id)
 timer();timer();timer()
 assert.equal((await second).status,504)
 const last=messages.at(-1).value.id
 assert.notEqual(last,next)
 reply(last)
 assert.equal((await third).status,200)
 assert.equal(timer,null)
 console.log('Lost reply, late reply, timeout and queue recovery passed')
})().catch(e=>{console.error(e);process.exitCode=1})
