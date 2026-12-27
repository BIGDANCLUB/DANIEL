// Use a single local browser. No network requests leave this process.
const fs=require('node:fs'),path=require('node:path')
const {chromium}=require('playwright')
const root=path.resolve(__dirname,'../..'),deps=path.resolve(__dirname,'../staff/.cache/node_modules')
process.chdir(__dirname)
const mode=process.argv[2]||'test'
const arg=process.argv[3]||'test'
;(async()=>{
 const browser=await chromium.launch({args:['--no-sandbox','--enable-unsafe-swiftshader','--disable-gpu-watchdog','--disable-dev-shm-usage'],env:{...process.env,CHROMIUM_WEBGL_RENDERER:'lavapipe',LP_NUM_THREADS:'2'}})
 try{
  const page=await browser.newPage()
  page.on('pageerror',e=>console.log(e))
  page.on('console',e=>{if(!/GPU stall|deprecated/.test(e.text()))console.log(e.text().slice(0,4000))})
  await page.route('**/*',r=>{
   const u=new URL(r.request().url()),q=u.pathname
   if(u.hostname!=='dm.local')return r.abort()
   if(q==='/')return r.fulfill({contentType:'text/html',body:'<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/","@pixiv/three-vrm":"/vrm.js"}}</script>'})
   const f=q==='/vrm.js'?path.join(deps,'@pixiv/three-vrm/lib/three-vrm.module.js'):path.join(q.startsWith('/three/')?deps:root,q)
   if(!fs.existsSync(f))return r.fulfill({status:404,body:''})
   return r.fulfill({path:f,contentType:f.endsWith('js')?'text/javascript':'application/octet-stream'})
  })
  await page.exposeFunction('save',(file,data)=>{
   if(!/^(work|out)\/[\w.-]+$/.test(file))throw Error(file)
   fs.writeFileSync(file,data.startsWith('data:')?Buffer.from(data.split(',')[1],'base64'):data)
  })
  await page.goto('http://dm.local/')
  await page.evaluate(async ([mode,arg])=>(await import('/cpp_avatar/v7hands/studio.mjs')).render(mode,arg),[mode,arg])
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
