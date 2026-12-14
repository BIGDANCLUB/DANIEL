// Check the single-file viewer from a file URL with the network disabled.
const {chromium}=require('playwright')
const {pathToFileURL}=require('node:url')
const fs=require('node:fs')
const path=require('node:path')
const assert=require('node:assert/strict')

async function test(){
  const browser=await chromium.launch({args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']})
  try{
    const page=await browser.newPage({viewport:{width:1200,height:795},offline:true})
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message.slice(0,256)))
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,256))})
    page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('Unexpected network request')})
    await page.goto(pathToFileURL(path.resolve('out/kanamori_viewer.html')).href)
    await page.waitForSelector('aside[aria-busy=false]')
    const click=name=>page.click('#'+name)
    const keys=['stand','drive','window','one','point','recline','down','t']
    for(const key of keys){
      await click('poses-'+key)
      const deviation=await page.evaluate(key=>{
        const {T,model}=window.ctx
        let worst=0
        for(const [name,bone] of Object.entries(model.humanoid.humanBones)){
          const q=model.humanoid.getNormalizedBoneNode(name).quaternion.clone().normalize()
          const expected=new T.Quaternion()
          if(key!=='t')expected.fromArray(poses[key].bones[name].rotation).normalize()
          worst=Math.max(worst,q.angleTo(expected))
        }
        return worst
      },key)
      assert.ok(deviation<1e-6,'Invalid normalized rotation in '+key)
    }
    await click('poses-drive')
    await click('guides')
    assert.equal(await page.evaluate(()=>window.props.visible),false)
    await click('framing-hand')
    await click('framing-face')
    await click('angles-0')
    const count=await page.evaluate(()=>{
      const {model}=window.ctx
      const manager=model.expressionManager
      const presets=Object.keys(manager.expressionMap)
      for(const key of presets){
        const selector=['feelings','blink','mouth','gaze'].map(id=>document.getElementById(id+'-'+key)).find(Boolean)
        if(!selector)throw Error('Missing expression control '+key)
        selector.click()
        if(manager.getValue(key)!==1)throw Error('Inactive expression '+key)
      }
      return presets.length
    })
    assert.equal(count,17)
    await click('feelings-happy')
    await page.locator('#amount').fill('46')
    const value=await page.evaluate(()=>window.ctx.model.expressionManager.getValue('happy'))
    assert.ok(Math.abs(value-.46)<1e-5)
    await click('restore')
    await click('poses-stand')
    await click('framing-all')
    const waiting=page.waitForEvent('download')
    await click('save')
    const download=await waiting
    const png=fs.readFileSync(await download.path())
    assert.equal(png.toString('ascii',1,4),'PNG')
    assert.equal(png[25],6,'Expected RGBA')
    const dims=[png.readUInt32BE(16),png.readUInt32BE(20)]
    assert.ok(Math.max(...dims)>=2300 && png.length>100000)
    fs.writeFileSync('.tmp/offline_export.png',png)
    await page.setViewportSize({width:390,height:844})
    await click('poses-window')
    await click('guides')
    const responsive=await page.evaluate(()=>document.body.scrollWidth<=innerWidth&&document.querySelector('canvas').clientWidth<=innerWidth)
    assert.ok(responsive)
    assert.deepEqual(errors,[])
    const result={offline:true,views:keys,expressions:count,rgbaExport:dims,narrowLayout:responsive}
    console.log('Viewer OK',result)
    fs.writeFileSync('out/test_viewer.json',JSON.stringify(result,null,2)+'\n')
  }finally{await browser.close()}
}
test().catch(err=>{console.error(err);process.exitCode=1})
