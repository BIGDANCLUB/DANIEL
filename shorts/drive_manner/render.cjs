// node render.cjs still で構図確認。node render.cjs で両方を書き出す。
const {chromium}=require('playwright')
const fs=require('node:fs'),path=require('node:path')
const {spawn}=require('node:child_process')
const {once}=require('node:events')
const out='/home/user/out/drive_manner'
const files={'cast.png':'art/cast.png','van.png':'art/van.png','font.ttf':'../fonts/MPLUSRounded1c-ExtraBold.ttf'}
for(const name of ['three.module.js','three.core.js'])files[name]='../mamoru/paper/vendor/'+name
for(const name of ['town.js','preview.js'])files[name]=name
async function run(){
 fs.mkdirSync(out,{recursive:true})
 const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
  const page=await br.newPage()
  page.on('pageerror',e=>console.error(e))
  page.on('console',m=>{if(m.type()==='error') console.error(m.text())})
  await page.route('**/*',async route=>{
   const name=new URL(route.request().url()).pathname.slice(1)
   if(!name)return route.fulfill({contentType:'text/html',body:'<script type="module" src="./preview.js"></script>'})
   if(!Object.hasOwn(files,name))return route.abort()
   await route.fulfill({path:path.resolve(__dirname,files[name])})
  })
  await page.goto('http://localhost/')
  await page.waitForFunction(()=>window.frame!==undefined)
  const still=process.argv[2]==='still'
  for(const mode of ['A','B']){
   const enc=still?null:spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-vcodec','mjpeg','-framerate','30','-i','-','-i',out+'/voice.wav','-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-metadata','comment=VOICEVOX:春日部つむぎ / VOICEVOX:青山龍星','-movflags','+faststart',out+'/test_'+mode+'.mp4'],{stdio:['pipe','ignore','inherit']})
   const done=enc&&once(enc,'close')
   for(let i=0;i<192;i++){
    if(still&&![0,27,53,94,115,154,190].includes(i))continue
    const jpeg=Buffer.from(await page.evaluate(([m,f])=>window.frame(m,f),[mode,i]),'base64')
    if(still)fs.writeFileSync(out+'/'+mode+i+'.jpg',jpeg)
    else if(!enc.stdin.write(jpeg))await once(enc.stdin,'drain')
   }
   if(enc){enc.stdin.end();if((await done)[0]!==0)throw Error('ffmpeg')}
  }
 }finally{await br.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
