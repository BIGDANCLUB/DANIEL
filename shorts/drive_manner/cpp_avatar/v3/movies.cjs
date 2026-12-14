// Render straight to the encoder, keeping the intermediate frames lossless.
const {spawn}=require('node:child_process')
const {once}=require('node:events')
const fs=require('node:fs')
const {movies}=require('./shots.cjs')
module.exports=async function exportTakes(page,filter){
  for(const [name,scenes] of Object.entries(movies)){
    if(filter&&!filter.split(',').includes(name))continue
    const file='v3/.tmp/'+name+'.mp4'
    const enc=spawn('ffmpeg',['-v','error','-y','-framerate','30','-f','image2pipe','-vcodec','png','-i','-',
      '-filter_threads','2','-an','-c:v','libx264','-threads','3','-preset','fast','-pix_fmt','yuv420p','-crf','15',
      '-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
      '-movflags','+faststart',file],{stdio:['pipe','ignore','inherit']})
    const done=once(enc,'close')
    let total=0
    for(const [n,opts] of scenes){
      const w=name==='motion'?720:1080,h=w*16/9
      for(let f=0;f<n;f++){
        const b64=await page.evaluate(o=>v.draw(o),{...opts,time:f/30,w,h})
        if(!enc.stdin.write(Buffer.from(b64,'base64')))await once(enc.stdin,'drain')
        if(++total%30===0)console.log(name,total,'frames')
      }
    }
    enc.stdin.end()
    const [code]=await done
    if(code!==0)throw Error('ffmpeg exit '+code)
    fs.renameSync(file,'out/v3/'+name+'.mp4')
    console.log('OK',name,total)
  }
}
