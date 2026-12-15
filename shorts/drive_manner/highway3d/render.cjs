// Local-only test harness. Resolve imports through Playwright without exposing a file server.
const fs=require('node:fs'), path=require('node:path')
const tmp=path.resolve('.tmp')
fs.mkdirSync(tmp,{recursive:true})
process.env.TMPDIR=tmp
const {chromium}=require('playwright')
const root=path.resolve('..')
const deps=path.resolve('../cpp_avatar/staff/.cache/node_modules')
const flags=process.argv.slice(2)
const fast=flags.includes('--quick'), bench=flags.includes('--bench')
const dir=fast?'.tmp/views':'out/views'
fs.mkdirSync(dir,{recursive:true})
async function run(){
 const browser=await chromium.launch({args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage','--disable-gpu-shader-disk-cache'],env:{...process.env,HOME:tmp}})
 try{
  const page=await browser.newPage()
  page.on('pageerror',err=>console.error(err))
  page.on('console',e=>{if(!e.text().includes('GPU stall')) console.log(e.text().slice(0,400))})
  await page.route('**/*',route=>{
   const u=new URL(route.request().url()),p=u.pathname
   if(u.hostname!=='dm.local')return route.abort()
   if(p==='/')return route.fulfill({contentType:'text/html',body:'<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/","@pixiv/three-vrm":"/vrm.js"}}</script>'})
   const f=p==='/vrm.js'?path.join(deps,'@pixiv/three-vrm/lib/three-vrm.module.js'):
     p==='/poses'?path.join(root,'cpp_avatar/kanamori/out/poses.json'):
     p.startsWith('/three/')?path.join(deps,p):path.join(root,p)
   if(!f.startsWith(root+'/')||!(/\.(glb|vrm|m?js|json|hdr|png|jpg)$/).test(f)||!fs.existsSync(f)){
     console.error('Missing',p)
     return route.abort()
   }
   return route.fulfill({path:f,contentType:f.endsWith('js')?'text/javascript':f.endsWith('json')?'application/json':'application/octet-stream'})
  })
  await page.goto('http://dm.local/')
  const requested=flags.filter(x=>!x.startsWith('--'))
  const names=await page.evaluate(async opts=>{
    window.v=await import('/highway3d/views.mjs')
    return v.start(opts)
  },{requested,fast,bench})
  const records=[]
  for(const name of names){
    const since=Date.now()
    const r=await page.evaluate(async name=>v.draw(name),name)
    const data=Buffer.from(r.data,'base64')
    delete r.data
    const file=r.file&&!fast?r.file:dir+'/'+name+(r.png?'.png':'.jpg')
    fs.writeFileSync(file,data)
    r.totalMs=Date.now()-since
    console.log(name,r.triangles, r.totalMs+'ms')
    records.push(r)
  }
  if(bench)fs.writeFileSync('out/benchmark.json',JSON.stringify(records,null,2)+'\n')
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
