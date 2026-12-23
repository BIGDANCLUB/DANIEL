// 水無瀬の 360 度の試し動画（縦 1080×1920）。node turn.cjs body|bust|face
const cp=require('node:child_process'),{once}=require('node:events'),{run,tmp}=require('./render.cjs')
const part=process.argv[2],fps=30,still1=process.argv[3]
const st=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)}, on=(t,a,b)=>st(a,a+.25,t)*(1-st(b-.25,b,t)), bl=(t,...c)=>Math.max(0,...c.map(x=>1-Math.abs(t-x)/.09))
const P={body:{sec:7,span:1120,y:505,face:t=>({smile:.6,blink:bl(t,.9,6.1)})},
 bust:{sec:7,span:560,y:262,face:t=>({smile:.6,blink:bl(t,.8,6.2)})},
 // 顔：最後の 6 秒は正面〜斜めをゆっくり振りながら表情を見せる
 face:{sec:14,span:345,y:100,yaw:t=>t<7?t*360/7:38*Math.sin((t-7)*Math.PI*2/7),
  face:t=>t<7?{smile:.6,blink:bl(t,.8,6.2)}:{smile:.5*(1-on(t,8.6,13.9)),surprised:.45*on(t,8.7,10.2),aa:.35*on(t,8.8,9.7),worried:.9*on(t,10.2,11.8),happy:on(t,11.8,13.9),blink:bl(t,8.55,10.2)}}}[part]
const V='out/minase_v6.vrm'
run(async({studio})=>{const call=await studio(); await call('open',V)
 const shot=t=>call('still',V,{w:1080,h:1920,span:P.span,y:P.y,stage:true,time:0,take:'Vowels',yaw:P.yaw?P.yaw(t):t*360/P.sec,face:P.face(t)})
 if(still1){for(const t of still1.split(',').map(Number))require('node:fs').writeFileSync(tmp+'turn_'+part+'_'+t+'.jpg',Buffer.from((await shot(t)).split(',')[1],'base64'));return}
 const e=cp.spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',''+fps,'-vcodec','mjpeg','-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','16','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',tmp+'turn_'+part+'.mp4'],{stdio:['pipe','ignore','inherit']}),done=once(e,'exit')
 for(let i=0;i<P.sec*fps;i++){const d=await shot(i/fps); if(!e.stdin.write(Buffer.from(d.split(',')[1],'base64')))await once(e.stdin,'drain')}
 e.stdin.end(); const [c]=await done; if(c)throw Error('ffmpeg '+c)
}).catch(e=>{console.error(e);process.exitCode=1})
