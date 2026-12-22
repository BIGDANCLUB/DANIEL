// Stream frames directly into a single-threaded encoder. This also keeps
// each six-second rotation independently reproducible from the saved VRM.
const fs=require('node:fs'),cp=require('node:child_process'),{once}=require('node:events')
const {run}=require('../body/render.cjs')
process.chdir(__dirname)
const part=process.argv[2]||'body',rate=24,count=rate*6
if(!['body','face'].includes(part))throw Error('Choose body or face')
const view=part==='body'?{w:768,h:1280,span:1080,y:511,stage:true}:
  {w:972,h:1080,span:232,y:111,stage:true}
const file='spin_'+part+'.mp4'
run(async({studio})=>{
  const call=await studio()
  await call('open','v6')
  const encoder=cp.spawn('ffmpeg',['-v','error','-y','-threads','1','-f','image2pipe','-framerate',String(rate),
    '-vcodec','mjpeg','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p',
    '-c:v','libx264','-preset','veryfast','-crf','15','-threads','1','-movflags','+faststart',
    '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','.tmp/'+file],{stdio:['pipe','ignore','inherit']})
  const done=once(encoder,'exit')
  try{
    for(let i=0;i<count;i++){
      const data=await call('still','v6',{...view,yaw:i*360/count,time:0,take:'Vowels',face:{smile:.75}})
      if(!encoder.stdin.write(Buffer.from(data.split(',')[1],'base64')))await once(encoder.stdin,'drain')
    }
  }finally{encoder.stdin.end()}
  const [code]=await done
  if(code!==0)throw Error('ffmpeg exited with '+code)
  const stream=JSON.parse(cp.execFileSync('ffprobe',['-v','error','-show_streams','-of','json','.tmp/'+file])).streams[0]
  if(+stream.nb_frames!==count||stream.width!==view.w||stream.height!==view.h)throw Error(file+' is incomplete')
  fs.renameSync('.tmp/'+file,'out/'+file)
  console.log(file,stream.width,stream.height,stream.nb_frames,'frames',stream.duration,'s')
}).catch(e=>{console.error(e);process.exitCode=1})
