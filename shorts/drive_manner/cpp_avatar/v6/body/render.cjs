const {ROOT}=require('./pack.cjs')
const fs=require('node:fs'),path=require('node:path'),http=require('node:http')
const {chromium}=require('playwright')
const lib=ROOT+'/v3/.cache/node_modules/'
const base=path.resolve(ROOT,'..')
const imports={three:'/lib/three/build/three.module.js','three/':'/lib/three/','@pixiv/three-vrm':'/lib/@pixiv/three-vrm/lib/three-vrm.module.js'}
const tmp=__dirname+'/.tmp/',out=path.resolve(__dirname,['v6','glb'].includes(process.argv[3])?'../merge/out':'out')+'/'
function route(req,res) {
  const p=decodeURIComponent(new URL(req.url,'http://127.0.0.1').pathname).slice(1)
  if(!p)return res.end('<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,"><script type="importmap">'+JSON.stringify({imports})+'</script>')
  const fail=()=>{res.writeHead(404);res.end()}
  if(p.includes('..')||!/^(cpp_avatar|cars3d|town3d|slope3d|highway3d|draft4_r3|dm002\/film|dm003\/film|lib|art\/minase3d|art\/minase_ref\/frames|aori3d|wagon3d|merge3d|dm006\/film)\//.test(p)||!(/\.(js|mjs|json|png|glb|hdr|vrm|webp|jpg)$/).test(p))return fail()
  let file=p.startsWith('lib/')?path.join(lib,p.slice(4)):path.join(base,p)
  if(/^dm00[36]\/film\/\.work\//.test(p))file=path.join(tmp,p)
  if(!fs.existsSync(file)){console.error('missing',p);return fail()}
  res.setHeader('Content-Type',p.endsWith('js')?'text/javascript':p.endsWith('png')?'image/png':'application/octet-stream')
  fs.createReadStream(file).on('error',fail).pipe(res)
}
const binary=(file,data)=>fs.writeFileSync(file,Buffer.from(data.split(',').at(-1),'base64'))
async function run(fn){
  const server=http.createServer(route)
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve))
  const browser=await chromium.launch({
    env:{...process.env,CHROMIUM_WEBGL_RENDERER:'lavapipe',CHROMIUM_LAVAPIPE_THREADS:'2',LP_NUM_THREADS:'2'},
    args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu-watchdog','--enable-unsafe-swiftshader','--disable-background-timer-throttling']
  })
  const errors=[]
  const tab=async()=>{
    const page=await browser.newPage()
    page.on('pageerror',e=>{errors.push(e.message);console.error(e.message)})
    page.on('console',m=>{if(m.type()==='error'){errors.push(m.text().slice(0,1800));console.error(m.text().slice(0,1800))}})
    await page.goto('http://127.0.0.1:'+server.address().port+'/')
    return page
  }
  const studio=async()=>{
    const page=await tab()
    await page.evaluate(async()=>{window.art=await import('/cpp_avatar/v6/body/studio.mjs')})
    return (key,...args)=>page.evaluate(([key,args])=>art[key](...args),[key,args])
  }
  try{
    await fn({tab,studio,binary,tmp,out})
    if(errors.length)throw Error(errors.join('\n'))
  }finally{
    await browser.close()
    server.close()
  }
}
if(require.main===module)run(async({tab,studio})=>{
  const mode=process.argv[2]||'proof'
  if(mode==='films'||mode==='time')return require('./films.cjs')({tab,studio,binary,tmp,out,mode})
  const call=await studio(),key=process.argv[3]||'body'
  const info=await call('open',key)
  console.log(key,info.bones,'human bones,',info.meshes,'drawables,',info.takes?.length,'takes')
  if(mode==="extents"){console.log(await call("extents",key,JSON.parse(process.argv[4])))}else if(mode==="proof"){
    for(const [name,o]of Object.entries(JSON.parse(process.argv[4]||'{"front":{},"side":{"yaw":90},"upper":{"span":242,"y":248},"seat":{"take":"Drive","span":820,"y":355,"z":160,"yaw":65}}')))
    {
      if(o.fromFilm)o.replay=JSON.parse(fs.readFileSync(tmp+'film-v6.json'))[o.fromFilm]
      binary(tmp+name+'.jpg',await call('still',key,o))
    }
  }else if(mode==='measure'){
    const r={};for(const k of ['v5',key]){await call('open',k);r[k]=await call('proportions',k)}
    fs.writeFileSync(out+'proportions.json',JSON.stringify(r,null,2)+'\n');console.log(r)
  }else if(mode==='check'||mode==='fit'){
    const result=await call(mode,key)
    fs.writeFileSync(out+mode+(key==='glb'?'_glb':'')+'.json',JSON.stringify(result,null,2)+'\n')
    console.log(JSON.stringify(result).slice(0,980))
  }else if(mode==='sheet'){
    await require('./sheets.cjs')({call,key,out,tmp,binary},process.argv.slice(4))
  }else throw Error(mode)
}).catch(e=>{console.error(e);process.exitCode=1})
module.exports={run,binary,tmp,out}
