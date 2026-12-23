// Local Playwright capture. Requests are resolved under drive_manner only.
const fs = require('node:fs'),
  path = require('node:path')
const { execFileSync } = require('node:child_process')
const { chromium } = require('playwright')
process.chdir(__dirname)
const args = process.argv.slice(2),
  has = (k) => args.includes('--' + k)
const names = args.filter((a) => !a.startsWith('--')),
  quick = has('quick'),
  movie = has('motion')
const root = path.resolve('..'),
  tmp = path.resolve('.tmp')
const deps = path.resolve('../cpp_avatar/staff/.cache/node_modules')
const folder = ".tmp/stills"
fs.mkdirSync(folder, { recursive: true })
process.env.TMPDIR = tmp
function store(name, v) {
  fs.writeFileSync('out/' + name + '.json', JSON.stringify(v, null, 2) + '\n')
}
async function run() {
  const browser = await chromium.launch({
    args: [
      '--no-sandbox',
      '--disable-gpu-watchdog',
      '--enable-unsafe-swiftshader',
      '--disable-dev-shm-usage',
      '--disable-gpu-shader-disk-cache',
    ],
    env: {
      ...process.env,
      HOME: tmp,
      XDG_CACHE_HOME: tmp,
      CHROMIUM_WEBGL_RENDERER: 'lavapipe',
      CHROMIUM_LAVAPIPE_THREADS: '2',
      LP_NUM_THREADS: '2',
    },
  })
  try {
    const page = await browser.newPage()
    page.on('pageerror', (e) => console.error(e.message.slice(0, 220)))
    page.on('console', (e) => {
      if (!/GPU stall|deprecated/.test(e.text())) console.log(e.text().slice(0, 236))
    })
    await page.route('**/*', (route) => {
      const { hostname, pathname: p } = new URL(route.request().url())
      if (hostname !== 'dm.local') return route.abort()
      if (p === '/favicon.ico') return route.fulfill({ status: 204 })
      if (p === '/')
        return route.fulfill({
          contentType: 'text/html',
          body: '<!doctype html><script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/":"/three/","@pixiv/three-vrm":"/vrm.js"}}</script>',
        })
      const f =
        p === '/vrm.js'
          ? path.join(deps, '@pixiv/three-vrm/lib/three-vrm.module.js')
          : path.join(p.startsWith('/three/') ? deps : root, p)
      if (!f.startsWith(root + '/') || !/\.(glb|vrm|m?js|png|json|hdr)$/.test(f) || !fs.existsSync(f))
        return route.abort()
      return route.fulfill({
        path: f,
        contentType: f.endsWith("js") ? "text/javascript" : f.endsWith(".png") ? "image/png" : 'application/octet-stream',
      })
    })
    await page.goto('http://dm.local/')
    const settings = {width:quick?288:movie?540:630,height:quick?512:movie?960:1120,
      quality:quick?1024:movie?1536:2560, actors:!has('street'), traffic:!has('no-mobs'),preview:movie}
    const start=Date.now()
    const cuts=await page.evaluate(async settings=>{
      const {studio}=await import('/pickup3d/views.mjs')
      window.st=await studio(settings)
      return window.st.set.cuts
    },settings)
    console.log('Loaded in', (Date.now()-start)/1000)
    for(const request of names){
      const [name,t]=request.split('@')
      const cut=cuts.find(c=>c.name===name)
      const sec=t===undefined?(cut?(cut.start+cut.end)/2:16):Number(t)
      const result=await page.evaluate(({name,sec})=>{
        const st=window.st
        st.render(sec,{camera:name,rehearse:true,u:.5})
        return {bytes:st.renderer.domElement.toDataURL('image/jpeg',.95).split(',')[1],
          triangles:st.renderer.info.render.triangles}
      },{name,sec})
      fs.writeFileSync(folder+'/'+request+'.jpg',Buffer.from(result.bytes,'base64'))
      console.log(request,result.triangles,(Date.now()-start)/1000)
    }
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
