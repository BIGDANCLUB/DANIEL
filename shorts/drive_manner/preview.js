import {parking} from './town.js'
const w=720,h=1280,band=305
const canvas=document.createElement('canvas')
canvas.width=w;canvas.height=h
const ctx=canvas.getContext('2d')
ctx.imageSmoothingQuality='high'
ctx.lineJoin='round'
async function load(path){
 const img=new Image()
 img.src=path
 await img.decode()
 return img
}
const [cast,van]=await Promise.all(['cast.png','van.png'].map(load))
const face=new FontFace('round','url(font.ttf)')
await face.load()
document.fonts.add(face)
const yellow='#ffda16'
function line(segments,y,title=false){
 const size=title?87:60
 ctx.font=title?'900 '+size+'px "Noto Sans CJK JP"':size+'px round'
 ctx.textBaseline='middle'
 const width=segments.reduce((sum,str)=>sum+ctx.measureText(str).width,0)
 ctx.save()
 ctx.translate(w/2,y)
 ctx.scale(Math.min(1,(w-(title?42:65))/width),1)
 ctx.lineWidth=title?1.1:14
 ctx.strokeStyle='#08060a'
 for(let pass=0;pass<2;pass++){
  let x=-width/2
  segments.forEach((str,i)=>{
   ctx.fillStyle=i%2?yellow:'#fff'
   if(!pass||title){if(title)ctx.strokeStyle=ctx.fillStyle;ctx.strokeText(str,x,0)}
   if(pass)ctx.fillText(str,x,0)
   x+=ctx.measureText(str).width
  })
 }
 ctx.restore()
}
let render
window.frame=(mode,f)=>{
 const shot=[30,63,102,144,192].findIndex(to=>f<to)
 const start=[0,30,63,102,144][shot]
 let u=(f-start)/[30,33,39,42,48][shot]
 u=u*u*(3-2*u)
 const H=h-band
 if(shot===1||shot===2){
  const woman=shot===1
  const width=506-(woman?34:65)*u
  ctx.drawImage(cast,(woman?512:0)+(512-width)/2,(woman?56:0)+u*52,width,H*width/w,0,band,w,H)
 }else if(mode==='B'){
  if(!render) render=parking(w,H)
  ctx.drawImage(render(shot,u),0,band)
 }else{
  const width=van.width*[1,1,1,.58+.10*u,.925+.075*u][shot]-(shot===0?u*63:0)
  const height=width*H/w
  const x=shot===3?72+u*84:(van.width-width)/2
  const y=shot===3?van.height-height-82:van.height-height-58+u*48
  ctx.drawImage(van,x,y,width,height,0,band,w,H)
 }
 ctx.fillStyle='#030304';ctx.fillRect(0,0,w,band)
 ctx.fillStyle=yellow;ctx.fillRect(0,band-5,w,5)
 line(['傷を嫌って'],112,true)
 line(['','２台分','とめる男'],219,true)
 if(f<63){line(['そこ、','２台分'],band+65);line(['ですよ！'],band+132)}
 else if(f<102)line(['知ってるよ。'],band+65)
 else {line(['隣に停められんの、'],band+65);line(['','嫌','なんだよ。'],band+132)}
 return canvas.toDataURL('image/jpeg',.97).split(',')[1]
}
