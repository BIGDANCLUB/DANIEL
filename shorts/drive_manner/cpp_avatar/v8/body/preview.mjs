import * as T from 'three'
import {stage,load} from '../look/studio.mjs'
import {applyShape} from '../../v7hands/shapes.mjs'
const V=(...v)=>new T.Vector3(...v),rad=Math.PI/180
function sheet(w,h){
 const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d')
 g.imageSmoothingQuality='high'
 return g
}
function save(k,g){return window.saveJpeg(k,g.canvas.toDataURL('image/jpeg',.965))}
function paint(g,src,standing){
 const {width:w,height:h}=g.canvas
 const bg=g.createRadialGradient(w*.46,h*.35,0,w*.5,h*.44,h*.66)
 bg.addColorStop(0,'#fff');bg.addColorStop(.57,'#f0f2fd');bg.addColorStop(1,'#c9d1ed')
 g.fillStyle=bg;g.fillRect(0,0,w,h)
 if(standing){
  g.save();g.translate(w*.5,h*.979);g.scale(1,.078)
  const spot=g.createRadialGradient(0,0,0,0,0,w*.43)
  spot.addColorStop(0,'#56548264');spot.addColorStop(1,'#74759c00')
  g.fillStyle=spot;g.fillRect(-w,-w,w*2,w*2);g.restore()
 }
 g.drawImage(src,0,0,w,h)
}
function rest(b){
 for(const [side,s] of [['left',1],['right',-1]]){
  b(side+'Shoulder').rotation.z=-s*7*rad
  b(side+'UpperArm').rotation.set(0,-s*.047,-s*72*rad,'ZXY')
  b(side+'LowerArm').rotation.set(0,-s*.08,s*8.25*rad)
  b(side+'Hand').rotation.set(s*.08,0,-s*5*rad)
  applyShape(b,side,'cover','soft',.1)
 }
}
async function original(){
 const img=new Image();img.src='../cpp_avatar/v8/ref/orig_turnaround.png';await img.decode()
 const g=sheet(img.width,img.height);g.drawImage(img,0,0)
 return g
}
export async function run(args){
 const quick=args.includes('quick'), r=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true})
 r.setClearColor(0x000000,0);r.shadowMap.enabled=!quick;r.shadowMap.type=T.PCFSoftShadowMap
 const scene=new T.Scene(),{key,back,fill}=stage(scene)
 key.shadow.mapSize.set(2048,2048)
 scene.background=null
 for(const o of [...scene.children])if(o.material?.isShadowMaterial)scene.remove(o)
 const {S,info}=await load(r,'/cpp_avatar/v8/body/body.glb')
 console.log('missing styles',JSON.stringify(info.miss))
 scene.add(S)
 const b=n=>S.getObjectByName(n)
 rest(b)
 function shoot(w,h,angle,pitch,at,size,ss=1){
  const cam=new T.OrthographicCamera(-w*size/h/2,w*size/h/2,size/2,-size/2,.01,10)
  const d=V(Math.sin(angle*rad)*Math.cos(pitch*rad),Math.sin(pitch*rad),Math.cos(angle*rad)*Math.cos(pitch*rad))
  cam.position.copy(d.multiplyScalar(2.8).add(V(...at)));cam.lookAt(...at)
  const rot=(x,y,z)=>V(x,y,z).applyAxisAngle(V(0,1,0),angle*rad)
  key.position.copy(rot(-1.3,3.0,2.6));back.position.copy(rot(1.8,2.2,-2.4))
  r.setSize(w*ss,h*ss);r.render(scene,cam)
  return r.domElement
 }
 if(args.includes('together')){
  const head=(await load(r,'/cpp_avatar/v8/head/head.glb')).S
  scene.add(head)
  const g=sheet(1650,1290)
  for(const [k,angle] of [0,39,90].entries()){
   const a=sheet(550,1290)
   paint(a,shoot(550,1290,angle,5.5,[0,.829,0],1.748,quick?1:1.5),true)
   g.drawImage(a.canvas,k*550,0)
  }
  await save('together',g)
  scene.remove(head)
 }
 const overlay=await original()
 for(const [name,angle,center] of [['front',0,283.6],['side',90,760],['back',180,1253.6],['34',37,null]]){
  const w=quick?460:736,h=quick?1050:1680
  const src=shoot(w,h,angle,4.7,[0,.725,0],1.514,quick?1:1.5)
  const g=sheet(w,h);paint(g,src,true);await save(name,g)
  if(center!==null){
   const scale=1005/1.657, H=1.514*scale,W=H*w/h,ox=center-W/2,oy=1014-.725*scale-H/2
   const mask=sheet(w,h);mask.drawImage(src,0,0,w,h)
   mask.globalCompositeOperation='source-in';mask.fillStyle='#00c6de';mask.fillRect(0,0,w,h)
   mask.globalCompositeOperation='destination-out'
   for(const [x,y] of [[1.8,1.8]])mask.drawImage(src,x*h/800,y*h/800,w,h)
   overlay.globalAlpha=.44;overlay.drawImage(src,ox,oy,W,H)
   overlay.globalAlpha=.94;overlay.drawImage(mask.canvas,ox,oy,W,H)
  }
 }
 await save('overlay',overlay)
 r.dispose()
}
