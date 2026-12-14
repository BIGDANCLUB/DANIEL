const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path')
const val=require('./.cache/node_modules/gltf-validator')
const mode=process.argv[2]||'quick',end=mode==='final'
const out='out/v3/',tmp='v3/.tmp/'
const files={vrm2:'out/minase_v2.vrm',v2:'out/minase_v2.glb',v3:'out/minase_v3.glb',vrm:'out/minase_v3.vrm'}
const save=(k,r)=>fs.writeFileSync(out+k+'.json',JSON.stringify(r,null,2))
async function validate(key){
  const r=await val.validateBytes(new Uint8Array(fs.readFileSync(files[key])),{maxIssues:150})
  save('validator_'+key,r)
  const {numErrors,numWarnings,numInfos,messages}=r.issues
  console.log(key,numErrors,'errors,',numWarnings,'warnings,',numInfos,'info',messages.filter(m=>m.severity<=1).slice(0,3))
  if(numErrors)throw Error('invalid asset')
}
async function run(){
 const vrm=mode==='vrm'||mode==='spring'||process.argv.includes('--vrm')
 await validate(vrm?'vrm':'v3')
 const browser=await chromium.launch({args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']})
 try{
  const page=await browser.newPage()
  page.on('pageerror',e=>console.error(e.message))
  page.on('console',e=>{if(!e.text().includes('GPU stall'))console.log(e.text().slice(0,400))})
  const root=path.resolve('v3/.cache/node_modules')
  await page.route('**/*',route=>{
    const u=new URL(route.request().url()),p=u.pathname
    if(u.hostname!=='stage.local')return route.abort()
    if(p==='/')return route.fulfill({contentType:'text/html',body:'<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/","@pixiv/three-vrm":"/vrm.js","three-mesh-bvh":"/three-mesh-bvh/build/index.module.js"}}</script>'})
    if(p.startsWith('/asset/'))return route.fulfill({contentType:'model/gltf-binary',path:files[p.slice(7)]})
    const file=p==='/vrm.js'?path.join(root,'@pixiv/three-vrm/lib/three-vrm.module.js')
      :p.endsWith('.mjs')?path.join('v3',p):path.join(root,p)
    return route.fulfill({contentType:'text/javascript',path:file})
  })
  await page.goto('http://stage.local/')
  await page.evaluate(async()=>{window.v=await import('/view.mjs')})
  const load=async key=>{
    const data=await page.evaluate(k=>v.open(k),key)
    console.log('loaded',key,data.clips.length||data.takes?.length||0,'takes')
    if(end||vrm)save('loaded_'+key,data)
  }
  const shot=async(file,opts)=>{
    const data=await page.evaluate(o=>v.draw(o),opts)
    fs.writeFileSync(file+'.png',Buffer.from(data,'base64'))
  }
  const batch=async (dir,jobs)=>{for(const [file,opt] of Object.entries(jobs))await shot(dir+file,opt)}
  await load(vrm?'vrm':'v3')
  if(mode==='movie')await require('./movies.cjs')(page,process.argv[3])
  const drive={take:'Drive',time:.2,show:'drive',w:936,h:890,span:791,y:351,z:156}
  const face={w:720,h:800,span:200,y:100,z:0,bg:0xffffff}
  const body={w:488,h:1140,span:1044,y:512,z:0}
  if(mode==='samples'||end){
    const checks={
      profile:{...face,w:770,h:870,a:-90,y:96,span:186},
      tips:{w:844,h:812,a:180,y:320,span:212,z:0,bg:0xffffff},
      back:{w:570,h:1090,a:180,y:218,span:450,z:0,bg:0xffffff},
      neutral:{...face,w:782,h:822,y:94,span:186},
      drive:{...drive,a:-78,pitch:4,w:934,h:1024,span:758,y:342,z:148,show:'studio'},
      notice:{...face,w:684,h:750,y:103,span:175,take:'Notice',time:.75,a:8},
      smile:{...face,w:684,h:750,y:103,span:175,take:'Itadakimasu',time:.75,a:-12}
    }
    for(const key of ['v3','vrm2']){
      if(key!=='v3'){await load(key);for(const item of Object.values(checks))if(!item.take)item.take='Vowels'}
      await batch(tmp+'compare_'+key+'_',checks)
    }
    if(end)await load('v3')
  }
  if(mode==='contact'||mode==='test'){
    const sets={Drive:[.12,1.4],Itadakimasu:[.3,1.58],Notice:[.68],Turn:[0,.551,1.07,1.77],RaiseHand:[.32,.79,1.638],Walk:[0,.241,.425,.682,.9],StepBack:[.29,.83]}
    const summary={fps:30,checks:{}}
    if(mode==='test'){
      const info=await page.evaluate(()=>v.meta())
      for(const [name,n] of info)sets[name]=Array.from({length:n+1},(_,i)=>i/30)
    }
    for(const [take,times] of Object.entries(sets)){
      if(process.argv[3]&&!process.argv[3].startsWith('--')&&!process.argv[3].split(',').includes(take))continue
      let result=await page.evaluate(([n,t,verbose])=>v.collisions(n,t,verbose),[take,times,mode==='contact'])
      summary.checks[take]={frames:times.length,intersections:result}
      console.log(take,times.length,JSON.stringify(result).slice(0,880))
      if(mode==='test')save('contact_'+(vrm?'vrm':'glb'),summary)
    }
  }
  if(end||mode==='sketch'){
    const {keep,shots,lines,movement,vowels}=require('./shots.cjs')
    if(end){
      save('cameras',{lines,movement,vowels})
      await batch(out,keep)
      await batch(tmp,shots)
    }else{
      const subset={...keep,...shots}
      for(const [k,o] of Object.entries(subset)){
        if(!k.match(/^(Walk|RaiseHand|Turn|StepBack)_/)&&!Object.keys(keep).includes(k)&&!vowels.includes(k)&&!['gripL','gripR','knee_inside'].includes(k))continue
        const width=328
        await shot(tmp+'s_'+k,{...o,w:width,h:Math.round(o.h*width/o.w)})
      }
    }
  }
  if(mode==='spring'||mode==='vrm'){
    const info=await page.evaluate(()=>v.springs())
    console.log('Live spring test',info.springJoints,info.samples)
    save('spring_test',info)
  }
  if(mode==='vrm'){
    const {keep}=require('./shots.cjs')
    for(const name of ['drive_three_quarter','grip','notice','itadakimasu','profile','hair_ends']){
      await shot(tmp+'checkVRM_'+name,keep[name])
    }
  }
  if(mode==='knee'){
    const {shots,keep}=require('./shots.cjs')
    await batch(tmp,{knee_inside:shots.knee_inside,knee_side:shots.knee_side,
       knee3:{...shots.knee_inside,a:60,pitch:18},behind:{...shots.knee_inside,a:125,pitch:14}})
  }
  if(mode==='digits'){
    const {keep}=require('./shots.cjs')
    for(const [i,a] of [4,51,91,133,162,194,238].entries())
      await shot(tmp+'d'+i,{...keep.grip,x:-99,y:247,z:224,span:132,w:604,h:507,a,pitch:i>4?36:13})
  }
  if(mode==='sets'){
    await batch(tmp,{
      window:{...drive,show:'window',w:1060,h:812,y:164,z:114,a:79,pitch:5,distance:1400,span:594,time:1.4},
      tall:{...drive,show:'window',w:540,h:960,y:144,z:89,a:76,pitch:4,distance:1270,span:632,time:1.4},
      notice:{...face,take:'Notice',time:.748,w:540,h:960,y:139,z:15,a:6,pitch:-4,distance:676,span:321,show:'lot'},
      food:{...face,take:'Itadakimasu',time:.75,w:540,h:960,y:201,z:95,a:-6,pitch:8,distance:944,span:512,show:'cafe'},
      spoon:{...face,take:'Itadakimasu',time:1.26,w:720,h:796,y:297,z:194,a:-6,pitch:32,span:253,show:'cafe'},
      meal:{...face,take:'Itadakimasu',time:.32,w:540,h:960,y:142,z:10,a:-9,pitch:5,distance:695,span:315,show:'cafe'},
      strap:{...drive,w:695,h:675,a:25,pitch:6,y:255,z:89,span:435}
    })
  }
  if(mode==='quick'||mode==='vrm'){
    await batch(tmp+(vrm?'vr_':''),{
      side:{...drive,a:90},angle:{...drive,a:41,pitch:10},other:{...drive,a:-63,pitch:7},
      hands:{...drive,w:840,h:640,span:178,x:-100,y:290,z:219,a:28,pitch:17,show:'grip'},
      fingers:{...drive,w:800,h:620,span:143,x:-104,y:278,z:250,a:3,pitch:6,show:'grip'},
      standing:{...body,take:'Vowels'},message:{...face,take:'Notice',time:.749},smile:{...face,take:'Itadakimasu',time:.76,a:-18},profile:{...face,take:'Vowels',a:-90},
      cafe:{take:'Itadakimasu',time:.33,a:22,w:840,h:960,span:515,y:221,z:71},
      wave:{take:'RaiseHand',time:.9,a:0,w:780,h:780,span:494,y:227},
      walk:{...body,take:'Walk',time:.053,a:-38},turn:{...body,take:'Turn',time:1.25,a:10},
      back:{...body,take:'Vowels',a:180}
    })
  }
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
