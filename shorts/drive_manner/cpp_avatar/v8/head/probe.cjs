// Playwright local routing. Review frames stay under head/.eye when the caller is assembling a sheet.
const fs = require('fs'), path = require('path'), {chromium} = require('playwright')
const root = path.resolve(__dirname, '../../..'), deps = path.join(root, 'cpp_avatar/staff/.cache/node_modules')
;(async () => {
 const request=JSON.parse(process.argv[2]||'{}')
 const scratch=request.eyeScratch
 const output=/^review-[a-zA-Z0-9_-]+$/.test(scratch)?path.join('.eye',scratch):'out'
 const b = await chromium.launch({args:['--no-sandbox','--enable-unsafe-swiftshader','--disable-gpu-watchdog','--disable-dev-shm-usage'],env:{...process.env,CHROMIUM_WEBGL_RENDERER:'lavapipe',LP_NUM_THREADS:'1'}})
 try {
  const p = await b.newPage()
  p.on('pageerror',e=>console.error(e))
  p.on('console',e=>{if(!/GPU stall|deprecated/.test(e.text())) console.log(e.text().slice(0,1500))})
  await p.route('**/*',r=>{
   const u=new URL(r.request().url()),q=u.pathname
   if(u.hostname!=='dm.local')return r.abort()
   if(q==='/')return r.fulfill({contentType:'text/html',body:'<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/","@pixiv/three-vrm":"/vrm.js"}}</script>'})
   const f=q==='/vrm.js'?path.join(deps,'@pixiv/three-vrm/lib/three-vrm.module.js'):path.join(q.startsWith('/three/')?deps:root,q)
   if(!fs.existsSync(f))return r.fulfill({status:404,body:''})
   return r.fulfill({path:f,contentType:/\.m?js$/.test(f)?'text/javascript':'application/octet-stream'})
  })
  await p.goto('http://dm.local/')
  // Use look/studio's perspective camera directly, keeping its JPEGs in head/out.
  const out=await p.evaluate(async a=>{
   if(!a.studio)return (await import('/cpp_avatar/v8/head/preview.mjs')).run(a)
   const {shots}=await import('/cpp_avatar/v8/look/studio.mjs')
   const result=await shots(a.studio)
   if(result.見つからない?.length)throw Error('Missing materials: '+result.見つからない.join(', '))
   console.log(a.studio.name, result.秒+'s')
   return {[a.studio.name+'.jpg']:result[a.studio.name]}
  }, request)
  for(const [k,v] of Object.entries(out))fs.writeFileSync(path.join(__dirname,output,path.basename(k)), Buffer.from(v.split(',')[1],'base64'))
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)})
