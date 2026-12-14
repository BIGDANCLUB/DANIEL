// Use the original film, stage, speech timings and cameras, without writing to
// draft2 or its render cache. Only this browser tab substitutes the module.
const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path')
const root=path.resolve('../..'),lib=path.resolve('.cache/node_modules')
const imports={three:'/lib/three/build/three.module.js','three/':'/lib/three/','@pixiv/three-vrm':'/lib/@pixiv/three-vrm/lib/three-vrm.module.js'}
const shots=[21.26,21.68,22.24,30.25,30.84,31.17]
async function render(){
  const browser=await chromium.launch({
    env:{...process.env,CHROMIUM_WEBGL_RENDERER:'lavapipe',CHROMIUM_LAVAPIPE_THREADS:'4'},
    args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu-watchdog','--enable-unsafe-swiftshader']
  })
  try{
    const tab=await browser.newPage()
    const errors=[]
    tab.on('pageerror',e=>errors.push(e.message))
    tab.on('requestfailed',r=>console.log(r.url(),r.failure()?.errorText))
    let swapped=false,loaded=false
    await tab.route('**/*',route=>{
      const url=new URL(route.request().url()),p=url.pathname
      if(url.hostname!=='film.local')return route.abort()
      if(p==='/')return route.fulfill({contentType:'text/html',body:'<!doctype html><script type="importmap">'+JSON.stringify({imports})+'</script>'})
      if(!/^\/(cpp_avatar|cars3d|town3d|draft2|audio|overlays|lib)\/[@.a-zA-Z0-9/_-]+\.(js|mjs|json|png|glb|hdr|vrm)$/.test(p)||p.includes('..'))return route.abort()
      let file=p.startsWith('/lib/')?path.join(lib,p.slice(5)):path.join(root,p)
      if(p==='/draft2/staff.js'){file='draft2_staff.mjs';swapped=true}
      if(p==='/cpp_avatar/staff/out/staff_v1.vrm')loaded=true
      if(!fs.existsSync(file)){console.error('Missing',p);return route.abort()}
      const contentType=p.endsWith('js')?'text/javascript':p.endsWith('png')?'image/png':'application/octet-stream'
      return route.fulfill({path:file,contentType})
    })
    await tab.goto('http://film.local/')
    await tab.evaluate(async()=>{window.frame=await (await import('/draft2/film.js')).build(540)})
    if(!swapped||!loaded)throw Error('Staff replacement was not used')
    const times=process.argv.includes('--sample')?Array.from({length:15},(_,i)=>+(21+i/10).toFixed(1)):shots
    for(const t of times){
      const b=Buffer.from(await tab.evaluate(t=>window.frame(t),t),'base64')
      if(b.length<2000)throw Error('Empty frame')
      fs.writeFileSync('.tmp/'+(times===shots?'shot_':'sample_')+t+'.jpg',b)
      console.log(t,b.length)
    }
    if(errors.length)throw Error(errors.join(','))
    if(times===shots)fs.writeFileSync('out/test_draft2.json',JSON.stringify({cuts:[15,21],width:540,substituted:swapped,loaded,seconds:shots,errors},null,2)+'\n')
  }finally{await browser.close()}
}
render().catch(e=>{console.error(e);process.exitCode=1})
