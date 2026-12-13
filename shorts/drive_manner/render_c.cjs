// node render_c.cjs still [frame ...] | node render_c.cjs
const {chromium}=require('playwright')
const fs=require('node:fs'),path=require('node:path')
const {spawn}=require('node:child_process')
const {once}=require('node:events')
const out='/home/user/out/drive_manner'
const files={'font.ttf':'../fonts/MPLUSRounded1c-ExtraBold.ttf','lips.json':'.work/lips.json'}
for(const name of ['three.module.js','three.core.js'])files[name]='../mamoru/paper/vendor/'+name
for(const name of ['film','model','cars','street','actors','lens'])files[name+'.js']='c/'+name+'.js'
async function run(){
 fs.mkdirSync(out,{recursive:true})
 const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
  const page=await br.newPage()
  page.on('pageerror',e=>console.error(e))
  page.on('console',m=>{if(!m.text().includes('GPU stall'))console.log(m.text())})
  await page.route('**/*',async route=>{
   const name=new URL(route.request().url()).pathname.slice(1)
   if(!name)return route.fulfill({contentType:'text/html',body:'<script type="module" src="./film.js"></script>'})
   if(!Object.hasOwn(files,name))return route.abort()
   await route.fulfill({path:path.resolve(__dirname,files[name])})
  })
  await page.goto('http://localhost/')
  await page.waitForFunction(()=>window.frame!==undefined,null,{timeout:120000})
  const still=process.argv[2]==='still'
  const frames=process.argv.length>3?process.argv.slice(3).map(Number):[0,27,42,53,71,94,115,138,154,190,201,251]
  const enc=still?null:spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-vcodec','mjpeg','-framerate','30','-i','-','-i',path.join(__dirname,'.work/voice_c.wav'),'-c:v','libx264','-threads','3','-preset','fast','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-metadata','comment=VOICEVOX:四国めたん / VOICEVOX:青山龍星','-movflags','+faststart',out+'/test_C.mp4'],{stdio:['pipe','ignore','inherit']})
  const done=enc&&once(enc,'close')
  const start=Date.now()
  for(let i=0;i<252;i++){
   if(still&&!frames.includes(i))continue
   const jpeg=Buffer.from(await page.evaluate(f=>window.frame(f),i),'base64')
   if(still)fs.writeFileSync(path.join(__dirname,'.work/C'+i+'.jpg'),jpeg)
   else if(!enc.stdin.write(jpeg))await once(enc.stdin,'drain')
   if(still||i%15===0)console.log(i,(Date.now()-start)/1000)
  }
  if(enc){enc.stdin.end();if((await done)[0]!==0)throw Error('ffmpeg')}
 }finally{await br.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
