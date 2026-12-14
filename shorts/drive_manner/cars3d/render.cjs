// Renders the delivered GLBs with three.js, including the articulated nodes.
const fs=require('node:fs'), path=require('node:path')
const {chromium}=require('playwright')
function pkg(n){
  for(let p of ['.cache/view/node_modules','../cpp_avatar/.cache/view/node_modules']){
    const root=path.resolve(p,n)
    if(fs.existsSync(root))return root
  }
  if (n==='three')return path.resolve(path.dirname(require.resolve('three')),'..')
  return path.dirname(require.resolve(n))
}
const root=pkg('three')
const validator=require(pkg('gltf-validator'))
const args=process.argv.slice(2)
const vehicles=(args[0]||'van,kei_mint,kei_yellow').split(',')
const requested=args[1]?.split(',')
const viewsFor=v=>requested || ['angle','front','side','rear','top','interior','rows','seats','door','back'].concat(v==='van'?['wheel','paint','close','driver','ride','seat','through','hero','lineup','before','after']:v==='kei_mint'?['wheel','driver','ride','seat']:[])
const draft=process.env.DRAFT==='1'
const dest=draft?'.tmp':'out'
const images=draft?dest:'out/views'
fs.mkdirSync(images,{recursive:true})
const cfg=JSON.parse(fs.readFileSync('out/seats.json')).cars
const hdr=process.env.HDR||'garden'
const safeDir=path.resolve('.tmp')
async function run(){
  if(!draft || requested?.includes('validate'))for(let v of vehicles){
    const data=fs.readFileSync('out/'+v+'.glb')
    const r=await validator.validateBytes(new Uint8Array(data),{maxIssues:100,writeTimestamp:false})
    const {numErrors,numWarnings,numInfos,messages}=r.issues
    console.log(v,{numErrors,numWarnings,numInfos},messages.slice(0,2))
    fs.writeFileSync(dest+'/'+v+'_validation.json',JSON.stringify(r,null,2))
    if(numErrors)process.exitCode=1
  }
  if(requested?.includes('validate'))return
  fs.mkdirSync(safeDir,{recursive:true})
  const browser=await chromium.launch({args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage','--disable-gpu-shader-disk-cache'],env:{...process.env,HOME:safeDir,TMPDIR:safeDir}})
  try{
    for(const v of vehicles){
      const views=viewsFor(v)
      const page=await browser.newPage()
      page.on('pageerror',e=>console.error(e))
      page.on('console',msg=>{if(!msg.text().includes('GPU stall'))console.log(msg.text())})
      await page.route('**/*',async route=>{
        const u=new URL(route.request().url())
        if(u.hostname!=='cars.local')return route.abort()
        let file=u.pathname
        if(file==='/')return route.fulfill({contentType:'text/html',body:'<!doctype html><script type="importmap">{"imports":{"three":"/build/three.module.js"}}</script>'})
        if(file==='/kei_mint'||file==='/kei_yellow')return route.fulfill({contentType:'model/gltf-binary',path:'out'+file+'.glb'})
        if(file==='/model')return route.fulfill({contentType:'model/gltf-binary',path:'out/'+v+'.glb'})
        if(file==='/poses')return route.fulfill({contentType:'application/json',path:'../cpp_avatar/kanamori/out/poses.json'})
        if(file==='/avatar')return route.fulfill({contentType:'model/gltf-binary',path:'../cpp_avatar/'+(v==='van'?'kanamori/out/kanamori_v1.vrm':'out/minase_v3.vrm')})
        if(file==='/sky')return route.fulfill({contentType:'application/octet-stream',path:'.cache/light/symmetrical_garden_'+(draft?'2k':'4k')+'.hdr'})
        if(file==='/light')return route.fulfill({contentType:'application/octet-stream',path:'.cache/light/'+(hdr==='garden'?'studio_garden':hdr)+'_'+(draft?'2k':'4k')+'.hdr'})
        if(['/diff','/nor_gl'].includes(file))return route.fulfill({contentType:'image/jpeg',path:'.cache/light/asphalt_02_'+file.slice(1)+'_2k.jpg'})
        if(file==='/pose.js'||file==='/shoot.js'||file==='/rig.js')return route.fulfill({contentType:'text/javascript',path:file.slice(1)})
        if(!/^\/(build|examples\/jsm)\/.*\.js$/.test(file))return route.abort()
        await route.fulfill({contentType:'text/javascript',path:path.join(root,file)})
      })
      await page.goto('http://cars.local/')
      await page.evaluate(async args=>{window.shoot=await (await import('/shoot.js')).studio(args)}, {v,spec:cfg[v],draft,hdr,views,yaw:process.env.YAW,exposure:process.env.EV,scale:+process.env.SCALE||(draft?1:1.5)})
      const fit=await page.evaluate(()=>({fit:window.fit,controls:window.motionTest}))
      if(fit.fit||v==='kei_yellow')fs.writeFileSync(dest+'/'+v+'_fit.json',JSON.stringify(fit,null,2))
      for(const k of views){
        if(k==='driver'&&v==='kei_yellow')continue
        const t=Date.now()
        const data=await page.evaluate(async k=>window.shoot(k),k)
        fs.writeFileSync(images+'/'+v+'_'+k+'.png',Buffer.from(data,'base64'))
        console.log(v,k,((Date.now()-t)/1e3).toFixed(2)+'s')
      }
      await page.close()
    }
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
