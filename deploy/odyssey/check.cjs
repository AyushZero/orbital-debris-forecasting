// Reuse the Odyssey Playwright workflows inside the Community Cloud component.
const fs=require('node:fs')
const hosted=process.argv[2]==='hosted'
const file=({camera:'camera_browser_test',operations:'operations_browser_test',demo:'demo_browser_test',custom:'custom_browser_test',portable:'exposure_browser_test',live:'live_browser_test',lab:'browser_test'})[process.argv[3]||'lab']
if(typeof file!=='string')throw Error('Choose camera, operations, demo, custom, portable, live or lab')
const variable=file==='browser_test'?'page':'p'
const src=fs.readFileSync('orbital_lab/'+file+'.cjs','utf8')
.replaceAll('timeout:55000','timeout:150000')
.replace(/setDefaultTimeout\(\d+\)/g,'setDefaultTimeout(150000)')
.replace(new RegExp('const '+variable+'=await (browser|b)\\.newPage'),'const topPage=await $1.newPage')
.replace(/(const topPage=await (?:browser|b)\.newPage.*)/, `$1
const ${variable}=wrap(topPage)`)
function wrap(topPage){
 let frame
 return new Proxy(topPage,{get(target,k){
  if(k==='goto')return async url=>{
   await topPage.goto(hosted?'https://odysseydemo.streamlit.app/':url,{waitUntil:'domcontentloaded',timeout:90000})
   if(hosted)console.log('Hosted page',new URL(topPage.url()).origin)
   const wake=topPage.getByText('Yes, get this app back up!',{exact:true})
   let clicked=false
   for(let i=0;i<220;i++){
    frame=topPage.frames().find(f=>f.url().includes('/component/streamlit_app.odyssey/'))
    if(frame)break
    if(hosted&&!clicked&&await wake.isVisible()){await wake.click();clicked=true}
    await topPage.waitForTimeout(1000)
   }
   if(!frame)throw Error('Missing Odyssey component')
   if(hosted)topPage.on('pageerror',e=>console.log(e.message.slice(0,160)))
   await frame.waitForSelector('#run')
   await frame.waitForSelector('#library')
   if(hosted)console.log('Bounded cloud retry loaded',await frame.evaluate(()=>typeof transmit==='function'))
   console.log('Frame ready',new URL(frame.url()).pathname)
  }
  if(k==='keyboard')return target.keyboard
  const receiver=frame&& !['title','screenshot','waitForEvent','setViewportSize','on','setDefaultTimeout'].includes(k)?frame:target
  if(hosted&&['click','waitForSelector','waitForEvent'].includes(k))return async(...args)=>{
   console.log(k,args[0])
   try{
    if(args[0]==='#savefit'){
     await frame.waitForFunction(()=>document.querySelector('#recover')?.disabled===false,null,{timeout:240000})
     if(!await frame.locator('#savefit').count())throw Error(await frame.innerText('#fit'))
    }
    const value=await receiver[k](...args)
    if(args[0]==='#lookup')console.log('Catalogue',await frame.innerText('#freshness'))
    return value
   }
   catch(e){
    console.log('State',await frame.locator('#status,#tabs,#source').allInnerTexts())
    throw e
   }
  }
  if(hosted&&k==='on')return (event,fn)=>target.on(event,msg=>{
   if(event==='console'&&msg.type()==='error'){
    const url=msg.location().url
    if(url&&url.startsWith('https:')&&['/js/heap-.js','/api/v1/app/event/open','/api/v2/user/details'].includes(new URL(url).pathname)){
     console.log('Cloud shell',new URL(url).pathname,msg.text().slice(0,75))
     return
    }
   }
   fn(msg)
  })
  return receiver[k].bind(receiver)
 }})
}
new Function('require','wrap',src)(require,wrap)
