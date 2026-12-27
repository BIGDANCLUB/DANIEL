import { perform,cameraPose,stills,reachHand } from './performance.mjs'
import { probe } from './grip.mjs'
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { minaseDriver } from '../minase_driver.mjs'
import { applyShape } from './shapes.mjs'
const V=(...x)=>new T.Vector3(...x),Q=()=>new T.Quaternion()
const rad=Math.PI/180
const vec=(p)=>p.toArray().map(x=>+x.toFixed(4))
const at=b=>b.getWorldPosition(V())
const poses=['open','point','peace','fist','cover','wave']
const wristViews=['open','back','point','peace','fist','soft','cover','wheel']

async function setup(ver){
 const scene=new T.Scene()
 const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
 renderer.setSize(480,480,false)
 const car=(await new GLTFLoader().loadAsync('/exit3d/out/mob2_compact.glb')).scene
 const W=car.getObjectByName('World'),spec=W.userData
 const driver=await minaseDriver(car,'./out/minase_'+ver+'.vrm')
 scene.add(car)
 const b=driver.bone
 const light=new T.DirectionalLight(0xffeee6,2.25)
 light.position.set(-.42,1,1)
 scene.add(light,new T.HemisphereLight(0xfffbfa,0xffede0,1.38))
 scene.background=new T.Color(0xf8f9fb)
 driver.pose({t:0})
 const H=V(...spec.driver_hip)
 const head=at(b('head')).sub(H)
 console.log(ver,'head',vec(head),'shoulder',vec(at(b('rightUpperArm')).sub(H)), 'eye ref',spec.eyes,'World',vec(at(W)))
 async function outside(){
  const {daylight}=await import('/highway3d/studio.mjs')
  const lightRig=await daylight(scene,renderer,512)
  renderer.shadowMap.enabled=false
  scene.environmentIntensity=.73
  lightRig.sun.intensity=1.24
  light.intensity=1.15
  const lot=(await new GLTFLoader().loadAsync('/market3d/out/market.glb')).scene
  for(const n of ['Building','Gate','Stops']){
    const o=lot.getObjectByName(n);if(o)o.visible=false
  }
  lot.rotation.y=-Math.PI/2
  lot.position.set(11.3,-.001,5.4)
  car.traverse(o=>{if(o.material?.name==='Paint')o.material.color.setHex(0x34506f)})
  scene.add(lot)
  return lot
 }
 const bare=[]
 car.traverse(o=>{
  if(!o.isMesh)return
  if(['Window','Tint'].includes(o.material.name)){o.material.transparent=true;o.material.opacity=.025;o.material.depthWrite=false}
  if(!/Neck.shoulders.arms/.test(o.name+' '+o.parent?.name))bare.push(o)
 })
 function setBare(isBare){for(const o of bare)o.layers.set(isBare?1:0)}
 function showShape(name,side='right',from=name,t=1){
  setBare(true)
  const s=side==='right'?-1:1
  driver.pose({t:0,act:(hd,q,old)=>{
   reachHand(b,hd,side,[[s*.15,.47,.11],[s*.19,-1,.63],[0,1,0],[-s,0,0]])
   if(ver==='v6')old(side,['cover','wheel','wave'].includes(name)?'soft':name)
   else applyShape(b,side,from,name,t)
  }})
 }
 function capture(cam){
  renderer.render(scene,cam)
  return renderer.domElement
 }
 function atlas(names,angles,size,side='right'){
  const cv=document.createElement('canvas')
  cv.width=size*names.length;cv.height=size*angles.length
  const ctx=cv.getContext('2d')
  renderer.setSize(size,size,false)
  for(let i=0;i<names.length;i++){
   const name=names[i],a=Array.isArray(name)?name:[name==='back'?'open':name]
   showShape(a[0],side,a[1],a[2])
   const wrist=at(b(side+'Hand'))
   for(let h=0;h<angles.length;h++){
    const angle=rad*(angles[h]+(name==='back'?180:0)),scale=ver==='v6'?.24:.19
    const cam=new T.OrthographicCamera(-scale/2,scale/2,scale/2,-scale/2,.135,.32)
    const center=wrist.clone().add(V(0,ver==='v6'?.061:.049,0))
    cam.position.copy(center).addScaledVector(V(Math.sin(angle),0,Math.cos(angle)),.225)
    cam.lookAt(center)
    ctx.drawImage(capture(cam),i*size,h*size)
   }
  }
  return cv.toDataURL('image/jpeg',.97)
 }
 const camera=new T.PerspectiveCamera(28,1,.02,20)
 function portrait(name,w=480,h=w){
  setBare(false)
  if(renderer.domElement.width!==w||renderer.domElement.height!==h)renderer.setSize(w,h,false)
  const t=typeof name==='string'?stills[name]:name
  perform(driver,spec,head,t)
  cameraPose(camera,head,H,t,w/h,w===h)
  return capture(camera)
 }
 return {outside,renderer,scene,car,W,b,driver,atlas,portrait,head,H,spec,showShape,capture,setBare}
}
async function six(st,size,file){
 const cv=document.createElement('canvas')
 cv.width=size*3;cv.height=size*2
 const ctx=cv.getContext('2d')
 poses.forEach((n,i)=>ctx.drawImage(st.portrait(n,size),size*(i%3),size*Math.floor(i/3)))
 await save(file,cv.toDataURL('image/jpeg',.97))
}
export async function render(mode,arg){
 if(mode==='compare')return (await import('./compare.mjs')).compare(setup)
 const st=await setup(mode==='v6'?'v6':'v7')
 if(mode==='inspect')await (await import('./inspect.mjs')).inspect(st,'work/'+arg+'-inspect.json')
 if(['test','v6','atlas'].includes(mode))
  await save('work/'+arg+'-atlas.jpg',st.atlas(wristViews,[0,45,90],320))
 if(['test','stages'].includes(mode))await save('work/'+arg+'-stages.jpg',st.atlas([0,.2,.4,.6,.8,1].map(t=>['fist','open',t]),[0,55,100],290))
 if(['test','grip'].includes(mode))await save('work/'+arg+'-grip.jpg',probe(st))
 if(['test','six'].includes(mode)){
  await st.outside()
  await six(st,520,'work/'+arg+'-six.jpg')
 }
 if(mode==='preview'){
  const list=[.1,.63,.75,.85,.96,1.06,1.18,1.34,1.5,1.9,2.3,2.6,2.8,3,3.3,3.6,3.83,4.2,4.62,5.1,5.9,6.6,7,7.52]
  const cv=document.createElement('canvas')
  cv.width=6*240;cv.height=4*300
  const ctx=cv.getContext('2d')
  list.forEach((t,i)=>{
   ctx.drawImage(st.portrait(t,240,300),(i%6)*240,Math.floor(i/6)*300)
   const hand=st.b('rightHand')
   console.log(t,vec(at(hand).sub(st.H)),Math.round(hand.quaternion.angleTo(Q())/rad))
  })
  await save('work/'+arg+'-preview.jpg',cv.toDataURL('image/jpeg',.96))
 }
 if(mode==='final'||mode==='movie'||mode==='hands'){
  const lot=await st.outside()
  if(mode!=='movie')await six(st,900,'out/hands.jpg')
  if(mode!=='hands'){
   // Camera stops moving after the rise. Freeze the stationary exterior
   // at that exact view. Car, belt and the entire driver stay in 3D.
   const [first,last]=arg.split("-").map(Number).concat(240)
   const start=first||0
   for(let f=start;f<last;f++){
    if(f===Math.max(start,51)){
     st.car.visible=false
     const plate=document.createElement('canvas');plate.width=720;plate.height=900
     plate.getContext('2d').drawImage(st.portrait(f/30,720,900),0,0)
     st.car.visible=true
     const tx=new T.CanvasTexture(plate);tx.colorSpace=T.SRGBColorSpace
     st.scene.background=tx;lot.visible=false
    }
    const cv=st.portrait(f/30,720,900)
    await save('work/frame'+String(f).padStart(3,'0')+'.png',cv.toDataURL('image/png'))
    if(f%15===0)console.log('frame',f,'time',Math.round(performance.now()/1000))
   }
  }
 }
 if(mode==='turn'){
  await save('work/'+arg+'-angles.jpg',st.atlas(['open','point','fist'],[0,22],720))
 }
}
