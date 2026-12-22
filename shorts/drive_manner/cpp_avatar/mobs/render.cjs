const fs=require('node:fs'),path=require('node:path'),http=require('node:http')
const {chromium}=require("playwright")
const root=path.resolve('../..')
const lib=path.resolve('../staff/.cache/node_modules')
const imports={three:'/lib/three/build/three.module.js','three/':'/lib/three/','@pixiv/three-vrm':'/lib/@pixiv/three-vrm/lib/three-vrm.module.js'}
const server=http.createServer((req,res)=>{
 const p=new URL(req.url,'http://localhost').pathname.slice(1)
 if(!p)return res.end('<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,"><script type="importmap">'+JSON.stringify({imports})+'</script>')
 const file=p.startsWith('lib/')?path.join(lib,p.slice(4)):path.join(root,p)
 if(!/^(lib|cpp_avatar|exit3d|town3d)\/[\w@./-]+\.(js|mjs|vrm|glb|hdr|json|jpg)$/.test(p)||p.includes('..')||!fs.existsSync(file)){
 res.writeHead(404);return res.end()}
 res.setHeader('Content-Type',p.endsWith('js')?'text/javascript':'application/octet-stream')
 fs.createReadStream(file).pipe(res)
})
const save=(p,data)=>fs.writeFileSync(p,Buffer.from(data.split(',')[1],"base64"))
async function run(){
 const browser=await chromium.launch({env:{...process.env,LP_NUM_THREADS:'2',CHROMIUM_WEBGL_RENDERER:'lavapipe',CHROMIUM_LAVAPIPE_THREADS:'2'},args:['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--disable-gpu-watchdog']})
 try{
  const page=await browser.newPage()
  page.on('console',m=>{if(['log','error'].includes(m.type())) console.log(m.text().slice(0,600))})
  page.on('pageerror',e=>console.error(e.message))
  await page.goto('http://127.0.0.1:'+server.address().port+'/')
  await page.evaluate(async()=>{window.studio=await import('/cpp_avatar/mobs/studio.mjs')})
  const call=(fn,...args)=>page.evaluate(([fn,args])=>studio[fn](...args),[fn,args])
  const mode=process.argv[2]
  const ids=process.argv.length>3?process.argv.slice(3).map(Number):[1,2,3]
  for(const i of ids){
   await call('load',i)
   if(mode==='quick'||mode==='wide'){
    const opts=mode==='quick'?[{},{yaw:43},{yaw:90},{face:{haa:1,aa:1}},{yaw:-31,face:{haa:1,aa:1,lookRight:.81}},{yaw:162}]:[{}, {yaw:-32},{yaw:82},{yaw:160}].map(o=>({...o,span:399,y:182,w:650,h:690}))
    for(const [j,o] of opts.entries())save('.tmp/q'+i+'-'+j+'.png',await call('photo',i,o))
   }
  }
 }finally{await browser.close()}
}
server.listen(0,'127.0.0.1',()=>run().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>server.close()))
