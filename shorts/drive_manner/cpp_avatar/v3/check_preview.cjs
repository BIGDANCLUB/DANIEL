const {chromium}=require('playwright')
const {pathToFileURL}=require('node:url')
const fs=require('node:fs')
const assert=require('node:assert/strict')
async function test(){
 const browser=await chromium.launch({args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']})
 try{
  const page=await browser.newPage({viewport:{width:1440,height:960},acceptDownloads:true})
  const errors=[],external=[]
  page.setDefaultTimeout(14000)
  page.on('pageerror',e=>{errors.push(e.message.slice(0,200));console.log(errors.at(-1))})
  page.on('console',e=>{if(e.type()==='error')console.log(e.text().slice(0,180))})
  await page.route(/https?:\/\//,route=>{external.push(route.request().url());route.abort()})
  await page.goto(pathToFileURL('out/v3/preview.html').toString())
  await page.waitForSelector('#screen canvas')
  async function checkSize(){
    assert.ok(await page.evaluate(()=>{
      const a=document.querySelector('canvas').getBoundingClientRect()
      const b=document.querySelector('#screen').getBoundingClientRect()
      return Math.abs(a.width-b.width)<2&&Math.abs(a.height-b.height)<2&&Math.abs(a.width/a.height-9/16)<.002
    }))
  }
  await checkSize()
  await page.screenshot({path:'v3/.tmp/desktop.png'})
  await page.setViewportSize({width:412,height:833})
  await checkSize()
  await page.screenshot({path:'v3/.tmp/mobile.png'})
  await page.setViewportSize({width:1440,height:960})
  await page.click('#vrm')
  await page.waitForFunction(()=>document.querySelector('#info').textContent.includes('VRM 1.0'))
  await page.locator('#list button').nth(6).click()
  await page.waitForFunction(()=>document.querySelector('#info').textContent.includes('Drive'))
  await page.click('#play');await page.waitForTimeout(590);await page.click('#play')
  const frame=+await page.inputValue('#bar')
  assert.ok(frame>0)
  await page.click('#next');assert.equal(+await page.inputValue('#bar'),frame+1)
  await page.click('#prev');assert.equal(+await page.inputValue('#bar'),frame)
  await page.selectOption('#camera',{index:2})
  await page.check('#alpha')
  assert.equal(await page.evaluate(()=>{
    const gl=document.querySelector('canvas').getContext('webgl2')
    const pixel=new Uint8Array(4);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);return pixel[3]
  }),0)
  const promise=page.waitForEvent('download')
  await page.click('#png')
  await (await promise).saveAs('v3/.tmp/cut.png')
  await page.uncheck('#alpha')
  await page.selectOption('#camera',{index:0})
  await page.screenshot({path:'v3/.tmp/desktopVRM.png'})
  await page.click('#glb')
  await page.waitForFunction(()=>document.querySelector('#info').textContent.includes('GLB'))
  const names=[]
  for(const b of await page.locator('#list button').all()){
    await b.click();names.push((await page.textContent('#info')).split(' ')[0])
  }
  assert.equal(new Set(names).size,11)
  const png=fs.readFileSync('v3/.tmp/cut.png')
  assert.equal(png.readUInt32BE(16),1080);assert.equal(png.readUInt32BE(20),1920)
  assert.equal(errors.length+external.length,0)
  console.log('Offline GLB / VRM, playback, frame step, transparent PNG and all 11 takes OK')
 }finally{await browser.close()}
}
test().catch(e=>{console.error(e.message.slice(0,350));process.exitCode=1})
