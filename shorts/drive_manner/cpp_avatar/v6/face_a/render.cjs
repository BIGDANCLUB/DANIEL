// A read-only server for the studio and the original film modules.
// Substitutions are confined to HTTP requests on this private loopback port.
const fs = require('node:fs')
const path = require('node:path')
const http = require('node:http')
const {chromium} = require('playwright')
const base = path.resolve(__dirname,'../..')
const drive = path.dirname(base)
const lib = path.join(base,'v3/.cache/node_modules')
const tmp = path.join(__dirname,'.tmp')
const out = process.env.FACE_DRAFT ? path.join(tmp,'draft') : path.join(__dirname,'out')
const model = process.env.FACE_FIT ? path.join(tmp,'fit/merge/out/minase_v6.vrm') : path.join(out,'minase_v6_face_a.vrm')
const mode = process.argv[2] || 'quick'
const imports = {
  three: '/lib/three/build/three.module.js',
  'three/': '/lib/three/',
  '@pixiv/three-vrm': '/lib/@pixiv/three-vrm/lib/three-vrm.module.js',
}
const server = http.createServer((req,res)=>{
  const p = decodeURIComponent(new URL(req.url,'http://127.0.0.1').pathname).slice(1)
  if (!p) return res.end('<!doctype html><meta charset="utf-8"><script type="importmap">'+JSON.stringify({imports})+'</script>')
  const fail = () => { res.writeHead(404); res.end() }
  if (p.includes('..') || !/^(cpp_avatar|cars3d|town3d|slope3d|highway3d|draft4_r3|dm00[236]\/film|lib|art\/minase3d|art\/minase_ref\/frames|aori3d|wagon3d|merge3d)\//.test(p) ||
      !/\.(js|mjs|json|png|glb|hdr|vrm|webp|jpg|jpeg)$/.test(p)) return fail()
  let file = path.join(drive,p)
  if (p.startsWith('lib/')) file = path.join(lib, p.slice(4))
  if (p === 'cpp_avatar/out/minase_v6.vrm') file = model
  if (p === 'cpp_avatar/out/minase_v5.vrm') file = path.join(base,'out/minase_v5_A_approved.vrm')
  if (/^dm00[36]\/film\/\.work\//.test(p)) file = path.join(tmp, p)
  if (!fs.existsSync(file)) {console.error('Missing',file);return fail()}
  const mime = {js:'text/javascript',mjs:'text/javascript',png:'image/png',jpg:'image/jpeg',json:'application/json'}
  res.setHeader('Content-Type',mime[p.split('.').at(-1)] || 'application/octet-stream')
  // Expose the studio's own canvas for measurements and lossless board assembly.
  if (p==='cpp_avatar/v5/studio.mjs') {
    let studio=fs.readFileSync(file,'utf8')
    if(mode==='matrix'){
      const anchor='  pose(key, options)\n'
      if(!studio.includes(anchor))throw Error('Missing pose in the studio')
      studio=studio.replace(anchor,anchor+'  if (options.afterPose) options.afterPose(models[key])\n')
    }
    return res.end(studio+'\nexport {draw, models, renderer, camera}\n')
  }
  fs.createReadStream(file).on('error',fail).pipe(res)
})
const binary = (file,data) => {
  const staging = file+'.writing'
  fs.writeFileSync(staging, Buffer.from(data.split(',').at(-1),'base64'))
  fs.renameSync(staging,file)
}
const save = (name,obj) => fs.writeFileSync(path.join(out,name+'.json'),JSON.stringify(obj,null,2)+'\n')
async function run() {
  const browser = await chromium.launch({
    env: {...process.env,CHROMIUM_WEBGL_RENDERER:'lavapipe',CHROMIUM_LAVAPIPE_THREADS:'2',XDG_CONFIG_HOME:path.join(tmp,'config')},
    args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu-watchdog','--enable-unsafe-swiftshader','--disable-background-networking'],
  })
  const origin = 'http://127.0.0.1:'+server.address().port+'/'
  const errors = []
  const tab = async ()=>{
    const page = await browser.newPage()
    page.on('pageerror',e=>{errors.push(e.message); console.error(e.message)})
    page.on('console',m=>{if(m.type()==='error'){console.error(m.text().slice(0,2000));errors.push(m.text().slice(0,200))}})
    await page.route('**/*',route=>route.request().url().startsWith(origin) ? route.continue() : route.abort())
    await page.goto(origin)
    return page
  }
  try {
    const page = await tab()
    await page.evaluate(async()=>{window.studio = await import('/cpp_avatar/v5/studio.mjs')})
    const invoke = (key,...args)=>page.evaluate(([k,a])=>studio[k](...a),[key,args])
    const capture = async (shots,version='v6')=>{
      console.log(version, (await invoke('open',version)).meshes,'meshes')
      for (const [k,options] of Object.entries(shots)) {
        if(!/^[\w.-]+$/.test(k)) throw Error('Invalid key')
        if(options.hide) await page.evaluate(([key,hide])=>{
          const entry=studio.models[key]
          entry.root.traverse(o=>{
            if(!o.isSkinnedMesh)return
            const {meshes}=entry.asset.parser.associations.get(o)||{}
            const name=entry.asset.parser.json.meshes[meshes]?.name||o.parent.name
            o.visible=!hide.some(s=>name.startsWith(s)||o.material?.name===s)
          })
        },[version,options.hide])
        binary(path.join(tmp,k+'.png'),await invoke('imageOf',version,{span:169,y:87,w:850,h:880,...options}))
      }
    }
    const env = {page,invoke,capture,tab,tmp,out,base,model,lib,save,binary}
    if(mode==='proof') await capture(JSON.parse(process.argv[3]),process.argv[4])
    else if(mode==='quick') await capture({front:{},quarter:{yaw:40},far:{yaw:55},side:{yaw:90},back:{yaw:180},tilt:{pitch:20,yaw:-25},under:{yaw:28,pitch:-20},scream:{face:{scream:1}},smile:{face:{smile:1}},shut:{face:{blink:1}}})
    else if (['review','compare','detail','matrix'].includes(mode)) {
      await page.evaluate(async()=>{window.boards=await import('/cpp_avatar/v6/face_a/boards.mjs')})
      const jobs=await page.evaluate(([mode,argv])=>boards.tasks(mode,argv),[mode,process.argv.slice(3)])
      for(const job of jobs) {
        const {jpg,metrics}=await page.evaluate(job=>boards.build(job),job)
        const dest=path.join(job.temp?tmp:out,job.name+'.jpg')
        binary(dest,jpg)
        console.log(job.name,metrics||'')
        if(metrics)save('measurements',metrics)
      }
    } else await require('./'+mode+'.cjs')(env)
    if(errors.length) throw Error(errors.join('\n'))
  } finally {await browser.close()}
}
server.listen(0,'127.0.0.1',()=>run().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>server.close()))
