const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
const fs=require('node:fs')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-gpu','--disable-extensions','--disable-background-networking']})
 const p=await browser.newPage({acceptDownloads:true,viewport:{width:1400,height:900}})
 const errors=[]
 p.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
 p.setDefaultTimeout(20000)
 const click=id=>p.click('#'+id)
 const launch=async()=>{
  await click('demoRun')
  await p.waitForFunction(()=>!document.querySelector('#dialog').open||!document.querySelector('#demoRun').disabled)
  assert.equal(await p.isVisible('#dialog'),false,await p.innerText('#demoStatus'))
  await click('review')
  assert.deepEqual(errors,[])
 }
 const example=async key=>{
  await click('library')
  await p.selectOption('#demoChoice',key)
  await p.waitForSelector('#demoRun:enabled')
  await launch()
 }
 try{
  await p.goto('http://127.0.0.1:'+process.argv[2]+'/')
  await p.waitForSelector('#intro',{state:'hidden'})
  await p.waitForSelector('#run:enabled')
  await example('shift')
  assert.match(await p.innerText('#comparison'),/difference/)
  await p.fill('#reviewSearch','none')
  assert.match(await p.innerText('#approaches'),/No matching/)
  await p.fill('#reviewSearch','Vega')
  await p.click('#approaches button')
  await example('descent')
  await p.waitForSelector('.groundMap')
  const dl=p.waitForEvent('download')
  await click('saveReview')
  const doc=JSON.parse(fs.readFileSync(await (await dl).path(),'utf8'))
  assert.equal(doc.assessment.entries[0].cases.length,3)
  await p.keyboard.press('Escape')
  await example('arrival')
  await p.click('#contactRows button')
  await click('earthMode')
  await p.waitForSelector('#lookup')
  const expected=Number((await p.innerText('#stamp')).match(/([0-9,]+) active records/)[1].replaceAll(',',''))-1
  assert.ok(expected>1000)
  // Playback omits objects invalid at the view epoch. Screening still counts
  // those catalogue records and reports unavailable arcs separately.
  let eligible
  async function verifyCoverage(){
   const download=p.waitForEvent('download')
   await click('saveReview')
   const report=JSON.parse(fs.readFileSync(await (await download).path(),'utf8'))
   const stats=report.assessment.coverage[0]
   console.log('Coverage',expected,stats.eligible,stats.unavailable,stats.partial)
   if(process.argv.includes('offline-live'))assert.equal(stats.eligible,expected)
   assert.ok(stats.eligible>=expected && stats.eligible-stats.unavailable>1000)
   assert.equal(stats.snapshot,report.operation.snapshot)
   assert.equal(report.operation.document.id,'20580')
   assert.ok(!report.assessment.encounters.some(h=>h.other==='20580'))
   if(eligible!=null)assert.equal(stats.eligible,eligible)
   eligible=stats.eligible
  }
  await p.fill('#lookup','20580')
  await p.waitForTimeout(550)
  await click('stateEditor')
  assert.equal(await p.inputValue('#opsIdent'),'20580')
  await p.fill('#opsP0',String(Number(await p.inputValue('#opsP0'))+1))
  for(const [id,val] of Object.entries({opsKg:'500',opsArea:'5',opsR:'.5'}))await p.fill('#'+id,val)
  await launch()
  await verifyCoverage()
  await p.keyboard.press('Escape')
  await click('undo')
  await p.waitForSelector('#lookup')
  await click('library')
  await click('makeRelease')
  const release=JSON.parse(await p.inputValue('#demoText'))
  assert.equal(release.id,'20580')
  release.fragment_cap=8
  await p.fill('#demoText',JSON.stringify(release))
  await click('applyDoc')
  await launch()
  await verifyCoverage()
  await p.keyboard.press('Escape')
  await click('undo')
  await p.waitForSelector('#lookup')
  await click('library')
  const upload=text=>p.setInputFiles('#demoFile',{name:'test.txt',mimeType:'text/plain',buffer:Buffer.from(text)})
  await upload('CCSDS_CDM_VERS = 1.0\nTCA = 2027-01-01T00:00:00\nOBJECT_DESIGNATOR = A\nOBJECT_DESIGNATOR = B\nMISS_DISTANCE = 42 [m]')
  await p.waitForFunction(()=>document.querySelector('#demoPreview').textContent.includes('42 m'))
  assert.ok(await p.isDisabled('#demoRun'))
  await upload('epoch_utc,x_km,y_km,z_km,vx_km_s,vy_km_s,vz_km_s\n2027-01-01T00:00:00Z,7000,0,0,0,7.5,0')
  await p.waitForSelector('#opsKg')
  assert.equal(await p.inputValue('#opsP0'),'7000')
  const tle='1 99999U 00001A   20152.00000000  .00000000  00000-0  40000-4 0    07\n2 99999  68.7549  22.9183 0030000  17.1887   5.7296 14.82367542    07'
  await upload(tle)
  await p.waitForFunction(()=>document.querySelector('#opsIdent')?.value==='99999')
  const gpX=Number(await p.inputValue('#opsP0'))
  const gp={OBJECT_NAME:'Artificial',OBJECT_ID:'2000-001A',EPOCH:'2020-05-31T00:00:00.000000',
   MEAN_MOTION:14.82367542,ECCENTRICITY:.003,INCLINATION:68.7549,RA_OF_ASC_NODE:22.9183,
   ARG_OF_PERICENTER:17.1887,MEAN_ANOMALY:5.7296,EPHEMERIS_TYPE:0,CLASSIFICATION_TYPE:'U',
   NORAD_CAT_ID:99998,ELEMENT_SET_NO:0,REV_AT_EPOCH:0,BSTAR:.00004,MEAN_MOTION_DOT:0,MEAN_MOTION_DDOT:0}
  await upload(JSON.stringify(gp))
  await p.waitForFunction(()=>document.querySelector('#opsIdent')?.value==='99998')
  assert.ok(Math.abs(Number(await p.inputValue('#opsP0'))-gpX)<.01)
  await upload('CCSDS_OEM_VERS = 2.0\nMETA_START\nCENTER_NAME = EARTH\nREF_FRAME = TEME\nTIME_SYSTEM = UTC\nMETA_STOP\n2027-01-01T00:00:00Z 7000 3 0.35 0 7.52 0\n2027-01-01T00:00:10Z 6999.6 78.2 .35 -.08 7.52 0')
  await p.waitForFunction(()=>document.querySelector('#demoPreview').textContent.includes('OEM samples'))
  const arc=JSON.parse(await p.inputValue('#demoText'))
  const population=JSON.parse(fs.readFileSync('orbital_lab/web/demos/shift.json','utf8'))
  await upload(JSON.stringify({...population,...arc,kind:'update'}))
  await p.waitForFunction(()=>document.querySelector('#opsIdent')?.value==='Scout')
  await launch()
  assert.match(await p.innerText('#comparison'),/difference/)
  assert.deepEqual(errors,[])
  console.log('Operations browser passed')
 }catch(e){
  console.error((await p.innerText('body')).slice(-500))
  throw e
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
