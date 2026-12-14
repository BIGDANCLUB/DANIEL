const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path')
const val=require('./.cache/node_modules/gltf-validator')
const mode=process.argv[2]||'quick'
const files={minase:'../out/minase_v3.vrm',kanamori:'../kanamori/out/kanamori_v1.vrm',glb:'out/staff_v1.glb',vrm:'out/staff_v1.vrm'}
const save=(k,r)=>fs.writeFileSync('out/'+k+'.json',JSON.stringify(r,null,2)+'\n')
async function validate(key){
  const r=await val.validateBytes(new Uint8Array(fs.readFileSync(files[key])),{maxIssues:180})
  save('validator_'+key,r)
  const {numErrors,numWarnings,numInfos,messages}=r.issues
  console.log(key,numErrors,'errors,',numWarnings,'warnings,',numInfos,'info',messages.filter(m=>m.severity<=1).slice(0,3))
  if(numErrors)throw Error('invalid asset')
}
async function run(){
 if(mode==='verify')for(const k of ['glb','vrm'])await validate(k)
 const browser=await chromium.launch({args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']})
 try{
  const page=await browser.newPage()
  page.on('pageerror',e=>console.error(e.message))
  page.on('console',e=>{if(!e.text().includes('GPU stall'))console.log(e.text().slice(0,350))})
  const root=path.resolve('.cache/node_modules')
  await page.route('**/*',route=>{
    const u=new URL(route.request().url()),p=u.pathname
    if(u.hostname!=='stage.local')return route.abort()
    if(p==='/')return route.fulfill({contentType:'text/html',body:'<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/","@pixiv/three-vrm":"/vrm.js","three-mesh-bvh":"/three-mesh-bvh/build/index.module.js"}}</script>'})
    if(p==='/minase.mjs')return route.fulfill({contentType:'text/javascript',path:'../v3/player.mjs'})
    if(p.startsWith('/asset/'))return route.fulfill({contentType:'model/gltf-binary',path:files[p.slice(7)]})
    const file=p==='/vrm.js'?path.join(root,'@pixiv/three-vrm/lib/three-vrm.module.js')
      :p.endsWith('.mjs')?path.basename(p):path.join(root,p)
    return route.fulfill({contentType:'text/javascript',path:file})
  })
  await page.goto('http://stage.local/')
  await page.evaluate(async()=>{window.v=await import('/view.mjs')})
  const load=async key=>{
    const data=await page.evaluate(k=>v.open(k),key)
    console.log('loaded',key,data.clips.length||data.takes?.length||0,'takes')
    if(mode==='verify')save('loaded_'+key,data)
  }
  const shot=async(file,opts)=>{
    const data=await page.evaluate(o=>v.draw(o),opts)
    fs.writeFileSync(file+'.png',Buffer.from(data,'base64'))
  }
  const batch=async (dir,jobs)=>{for(const [file,opt] of Object.entries(jobs))await shot(dir+file,opt)}
  await load('glb')
  if(mode==='verify'||mode==='probe'){
    await load('vrm')
    await page.evaluate(async()=>{window.test=await import('/verify.mjs')})
    for(const kind of mode==='probe'?[process.argv[4]||'glb']:['glb','vrm']){
      const rest=await page.evaluate(k=>test.checkRest(k),kind)
      console.log(kind,rest.metrics.heightM,'m')
      const checks=await page.evaluate(([k,list,d])=>test.checkMotion(k,list,d),[kind,process.argv[3]?.split(','),mode==='probe'?10:1])
      for(const [key,s] of Object.entries(checks.results))console.log(kind,key,s.frames,s.maxJoint,Math.round(s.maxAngle),s.maxFrame,Math.round(s.shoeErrorMm*100)/100,JSON.stringify(s.hits))
      if(mode==='verify')save('check_'+kind,{rest,...checks})
    }
  }
  if(mode==='final') {
    await load('vrm')
    const plan=require('./shots.cjs')
    await batch('out/',plan.keep)
    await batch('.tmp/',plan.samples)
    const {film}=await import('./camera.mjs')
    for(const [take,t] of Object.entries({Window:1.34,Bow:1.69,No:.84,Carry:1.37,Place:1.61})){
      await shot('.tmp/scene_'+take,{kind:'vrm',take,time:t,...film(take,t),w:720,h:1280,bg:'cafe'})
    }
  }
  if(mode==='final'||mode==='lineup'){
    if(mode!=='final')await load('vrm')
    await load('minase')
    await load('kanamori')
    const stand=JSON.parse(fs.readFileSync('../kanamori/out/poses.json')).poses.stand.bones
    const image=await page.evaluate(async s=>v.lineup(s,(await import('/minase.mjs')).minasePlayer),stand)
    fs.writeFileSync('.tmp/lineup.png',Buffer.from(image,'base64'))
  }
  if(mode==="movie"){await load("vrm");await require("./movie.cjs")(page)}
  if(mode==='quick')await batch('.tmp/',{f:{},s:{a:-90},o:{a:35},b:{a:180},full:{w:530,h:1250,span:1260,y:625},rear:{w:530,h:1250,span:1260,y:625,a:180}})
  if(mode==='thumb')await shot('.tmp/thumb',{w:512,h:512,span:307,y:151,a:12,bg:0xf1ebdf})
  if(mode==='vrmshots') {
    await load('vrm')
    for(const [name,opts] of Object.entries(JSON.parse(process.argv[3])))await shot('.tmp/v'+name,{...opts,kind:'vrm'})
  }
  if(mode==='shots')await batch('.tmp/',JSON.parse(process.argv[3]))
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
