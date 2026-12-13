import {T,probe,pi,group} from './model.js'
import {sunlight,street} from './street.js'
import {lens} from './lens.js'
import {car,dashboard} from './cars.js'
import {cast} from './actors.js'
const w=720,h=1280,band=305
const canvas=document.createElement('canvas')
canvas.width=w;canvas.height=h
const ctx=canvas.getContext('2d')
ctx.imageSmoothingQuality='high'
ctx.lineJoin='round'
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
const lip=await (await fetch('lips.json')).json()
const H=h-band
const gl=new T.WebGLRenderer({antialias:true,alpha:true})
gl.setSize(w,H)
gl.shadowMap.enabled=true
gl.shadowMap.type=T.PCFShadowMap
gl.shadowMap.autoUpdate=false
const scene=new T.Scene(),cam=new T.PerspectiveCamera(46,w/H,.026,110)
sunlight(scene);street(scene)
const cube=new T.CubeCamera(.05,100,probe);cube.position.set(0,1.32,.51)
gl.shadowMap.needsUpdate=true
cube.update(gl,scene)
scene.traverse(obj=>{
 if(obj.material?.userData.shop){
  Object.assign(obj.material,{envMap:probe.texture,reflectivity:.19,combine:T.AddOperation,needsUpdate:true})
 }
})
car(scene,0,0,0x101625)
car(scene,-3.825,-.42,0x56d9b6,true)
car(scene,3.825,-.48,0xfcb238,true)
car(scene,6.375,-.42,0xccd7ee,true)
const wait=car(scene,.12,7.31,0xf27460,true);wait.rotation.y=pi
const traffic=car(scene,0,12.33,0xf7ead9,true);traffic.rotation.y=-pi/2
const inside=dashboard(scene),act=cast(scene)
const expose=lens(gl,w,H,cam)
gl.shadowMap.needsUpdate=true
function camera(fov,x,y,z,tx,ty,tz){
 cam.fov=fov;cam.updateProjectionMatrix()
 cam.position.set(x,y,z);cam.lookAt(tx,ty,tz)
}
window.frame=f=>{
 const shot=[30,63,102,144,192,252].findIndex(to=>f<to)
 let u=(f-[0,30,63,102,144,192][shot])/[29,32,38,41,47,59][shot]
 u=.58*u+.42*u*u*(3-2*u)
 act(f,lip[f])
 traffic.position.x=13-f*.153
 wait.visible=shot===4
 if(shot===5 && f%3===0)gl.shadowMap.needsUpdate=true
 if(shot===0)camera(47,-2.49+1.86*u,2.43+.58*u,8.25-.65*u,0,.932,.62)
 if(shot===1)camera(45,-.829-.052*u,1.501,.972-.111*u,-1.55,1.497,.56)
 if(shot===2)camera(38,-1.383+.117*u,1.393,.853+.189*u,-.474,1.423,.55)
 if(shot===3)camera(45,-2.27+2.79*u,.643+.14*u,4.32,-.34+.56*u,.775,2.27)
 if(shot===4)camera(52,-3.06+3.39*u,6.53+7.47*u,6.65-2.67*u,0,.33,.38+u*.68)
 if(shot===5)camera(54-2*u,.53-.04*u,1.481,7.62-.289*(1-(1-u)**3),0,.885-.055*u,.77)
 inside.visible=shot===5
 inside.position.copy(cam.position);inside.quaternion.copy(cam.quaternion)
 expose(scene,[6,.69-.1*u,.895,2.38,10,5.5][shot],[3,9,6,4,1,3][shot])
 ctx.drawImage(gl.domElement,0,band)
 // Small moving catchlight on the lamp trim.
 if(shot===3){
  const point=new T.Vector3(-.87+.4*u,1.088,2.477-.043*(1-u)).project(cam)
  const b=Math.exp(-(((u-.396)/.127)**2))
  ctx.save();ctx.globalCompositeOperation='screen'
  ctx.translate(w*.5*(1+point.x),band+H*.5*(1-point.y))
  const glow=ctx.createRadialGradient(0,0,0,0,0,84)
  for(const [pos,color] of [[0,'#fffefa'],[.084,'#ffefbccc'],[.22,'#ffb76463'],[1,'#ff7b3400']])glow.addColorStop(pos,color)
  ctx.globalAlpha=b;ctx.fillStyle=glow;ctx.fillRect(-84,-84,168,168)
  ctx.rotate(.28);ctx.scale(1.4,.09);ctx.fillRect(-84,-84,168,168)
  ctx.restore()
 }
 ctx.fillStyle='#030304';ctx.fillRect(0,0,w,band)
 ctx.fillStyle=yellow;ctx.fillRect(0,band-5,w,5)
 line(['傷を嫌って'],112,true)
 line(['','２台分','とめる男'],219,true)
 if(f<63){line(['そこ、','２台分'],band+65);line(['ですよ！'],band+132)}
 else if(f<102)line(['知ってるよ。'],band+65)
 else if(f<192){line(['隣に停められんの、'],band+65);line(['','嫌','なんだよ。'],band+132)}
 else {line(['もう','一台','、'],band+65);line(['待ってますよ。'],band+132)}
 return canvas.toDataURL('image/jpeg',.98).split(',')[1]
}
