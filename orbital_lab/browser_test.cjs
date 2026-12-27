const {chromium}=require('playwright-core');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-gpu','--disable-background-networking','--disable-extensions']})
 try{
 const page=await browser.newPage({viewport:{width:1440,height:900},acceptDownloads:true})
 page.setDefaultTimeout(35000)
 const err=[]
 page.on('pageerror',e=>{err.push(e.message);console.log(e.message)})
 page.on('console',m=>{if(m.type()==='error')err.push(m.text())})
 const wait=async()=>{await page.waitForFunction(()=>!document.querySelector('#run').disabled);const s=await page.locator('#status').textContent();if(s)throw Error(s)}
 const out='results/odyssey-ui/'+Date.now()+'/'
 console.log(out)
 const shot=async(name)=>{await wait();await page.screenshot({path:out+name+'.png',fullPage:true})}
 await page.goto('http://127.0.0.1:'+Number(process.argv[2]||8765)+'/');await wait()
 await page.waitForSelector('#intro',{state:'hidden'})
 await shot('tracked');
const assert=require('node:assert/strict')
const change=async(id,v)=>{await page.selectOption('#'+id,v)}
const click=async s=>{await page.click(s)}
const option=async s=>click('#tabs button:text("'+s+'")')
const submit=async()=>{await click('#run');await wait()}
assert.match(await page.title(),/Odyssey/)
assert.match(await page.innerText('#calc'),/Radial speed/)
await click('#next');assert.equal(await page.inputValue('#pick'),'1')
await click('#follow');assert.equal(await page.getAttribute('#follow','aria-pressed'),'true')
await click('#texture');await shot('map');await click('#texture')
await click('#follow')
await page.locator('#settings input[type=range]').first().press('ArrowRight')
assert.equal(await page.inputValue('#count'),'65')
await page.fill('#count','64')
await option('Models')
assert.match(await page.innerText('#panel'),/SGP4/)
await option('Passes');await click('.pair');await click('#focus');await shot('close')
await click('#whatif')
await page.fill('#sigma','5000')
await page.fill('#hbr','2')
await click('#assume button')
await page.waitForSelector('#saveStudy')
await click('#close')
await click('#home');await click('#play');await page.waitForTimeout(380);await click('#play')
await change('model','regression');await submit()
await change('parent','fengyun');await change('model','least_squares');await submit()
await change('model','sgp4');await submit()
await click('[data-mode=synthetic]');await wait()
await change('calibration','iridium');await page.fill('#energy','200000');await submit()
await option('Release');await shot('breakup')
await click('#recon');await click('#recover');await page.waitForSelector('#savefit',{timeout:55000});await shot('reconstruction');await click('#close')
await click('[data-mode=encounter]');await wait();await shot('encounter')
await click('#jump');await shot('relative')
await change('edge','true');await submit()
assert.match(await page.innerText('#panel'),/Window edge/)
const download=page.waitForEvent('download');await click('#export');const file=await download
const obj=JSON.parse(require('fs').readFileSync(await file.path(),'utf8'));assert.equal(obj.risk.finite_window.samples,32768)
await page.setViewportSize({width:390,height:844})
await click('[data-mode=tracked]');await page.evaluate(()=>scrollTo(0,0));await shot('phone')
assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
if(err.length)throw Error(err.join());console.log('browser OK')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
