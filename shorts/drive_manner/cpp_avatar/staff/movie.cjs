// Render the plate and the actor in a single pass. No temporary lossy frames.
const {spawn}=require('node:child_process')
const {once}=require('node:events')
const fs=require('node:fs')
module.exports=async function record(page){
  const {film}=await import('./camera.mjs')
  const takes=await page.evaluate(()=>Object.fromEntries(Object.entries(v.actors.vrm.takes.takes)
    .filter(([k])=>['Window','Bow','No','Carry','Place'].includes(k)).map(([k,t])=>[k,t.frames])))
  const file='.tmp/service.mp4'
  const enc=spawn('ffmpeg',['-v','error','-y','-framerate','30','-f','image2pipe','-vcodec','png','-i','-',
    '-filter_threads','2','-an','-c:v','libx264','-threads','4','-preset','fast','-pix_fmt','yuv420p','-crf','15',
    '-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
    '-movflags','+faststart',file],{stdio:['pipe','ignore','inherit']})
  const done=once(enc,'close')
  try{
    for(const [take,frames] of Object.entries(takes)){
      for(let i=0;i<frames;i++){
        const time=i/30
        const b64=await page.evaluate(o=>v.draw(o),{kind:'vrm',take,time,...film(take,time),w:1080,h:1920,bg:'cafe'})
        if(!enc.stdin.write(Buffer.from(b64,'base64')))await once(enc.stdin,'drain')
      }
      console.log(take,frames,'frames')
    }
  } finally{enc.stdin.end()}
  const [code]=await done
  if(code!==0)throw Error('ffmpeg exit '+code)
  fs.renameSync(file,'out/service.mp4')
}
