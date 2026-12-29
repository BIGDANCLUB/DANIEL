/* Render serially from the delivered GLB. No writes in look/ or elsewhere in the repo. */
const fs=require('fs'),path=require('path'),{chromium}=require('playwright')
const root=path.resolve(__dirname,'../../..'),deps=path.join(root,'cpp_avatar/staff/.cache/node_modules')
;(async()=>{
 const trial=process.argv.includes('trial')
 const tmp=path.join(__dirname,'.work');fs.mkdirSync(tmp,{recursive:true});process.env.TMPDIR=tmp
 const opts={args:['--no-sandbox','--enable-unsafe-swiftshader','--disable-dev-shm-usage'],env:{...process.env,CHROMIUM_WEBGL_RENDERER:'lavapipe',LP_NUM_THREADS:'2'}}
 const browser=await chromium.launch(opts)
 try{
  const page=await browser.newPage()
  page.on('console',m=>{if(!/stall|deprecated/.test(m.text()))console.log(m.text().slice(0,1000))})
  page.on('pageerror',e=>console.error(e))
  await page.route('**/*',r=>{
   const u=new URL(r.request().url()),q=u.pathname
   if(u.hostname!=='local.body')return r.abort()
   if(trial&&q.endsWith('/body/body.glb'))return r.fulfill({path:path.join(__dirname,'.work/body.glb'),contentType:'model/gltf-binary'})
   if(q==='/frame.json')return r.fulfill({path:path.join(__dirname,'out/pose_params.json'),contentType:'application/json'})
   if(q==='/')return r.fulfill({contentType:'text/html',body:'<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/","@pixiv/three-vrm":"/vrm.js"}}</script>'})
   const f=q==='/vrm.js'?path.join(deps,'@pixiv/three-vrm/lib/three-vrm.module.js'):path.join(q.startsWith('/three/')?deps:root,q)
   if(!fs.existsSync(f))return r.fulfill({status:404,body:''})
   return r.fulfill({path:f,contentType:f.endsWith('js')?'text/javascript':f.endsWith('png')?'image/png':'application/octet-stream'})
  })
  await page.goto('http://local.body')
  await page.exposeFunction('saveJpeg',(k,u)=>fs.writeFileSync(path.join(__dirname,trial?'.work/trial':'out',k+'.jpg'),Buffer.from(u.split(',')[1],'base64')))
  if(['compare','neckband'].includes(process.argv[2])){
   await page.evaluate(async ([view,...args])=>(await import('/cpp_avatar/v8/body/cloth_review.mjs'))[view](args),process.argv.slice(2))
  }else await page.evaluate(async a=>(await import('/cpp_avatar/v8/body/preview.mjs')).run(a),process.argv.slice(2))
 } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
