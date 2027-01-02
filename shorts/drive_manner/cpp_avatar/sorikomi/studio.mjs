import * as T from 'three'
import { person } from '../../lot3d/cast.mjs'
import { applyLook } from './look.mjs'
const file = '../cpp_avatar/sorikomi/out/sorikomi_v1.vrm'
const rad = Math.PI/180
const blank = {amp:0,w:{}}
export async function review([mode='draft']) {
 const scene = new T.Scene(), r = new T.WebGLRenderer({ antialias:true,preserveDrawingBuffer:true })
 const sun=new T.DirectionalLight(0xfff1e4,2.25)
 sun.position.set(.71,1.1,-.71)
 scene.add(sun,new T.HemisphereLight(0xfffafa,0xe3dfe5,2.3))
 scene.background=new T.Color(0xffffff)
 if(mode==='drive')return (await import('./drive-review.mjs')).driving(scene,r,sun)
 const p=await person(file)
 scene.add(p.r)
 applyLook(p.r,{sun})
 function stand(angle=-.444,face={}){
   p.place(0,0,0,0)
   p.head(angle,0,0)
   p.both((sd,s)=>{
    p.b(sd+'UpperArm').rotation.z=-s*1.508
    p.b(sd+'LowerArm').rotation.y=-s*.09
    p.b(sd+'Hand').rotation.x=s*.53
    p.b(sd+'Foot').rotation.y=s*.22
    for(const finger of ['Index','Middle','Ring','Little'])
     for(const segment of ['Proximal','Intermediate','Distal'])p.b(sd+finger+segment).rotation.z=-s*.21
   })
   p.face({...face},{amp:0,w:face},1)
   p.r.updateMatrixWorld(true)
 }
 function render(w,h,y,size,yaw=0,pitch=0,z=0,x=0,distance=3){
   r.setSize(w,h)
   const cam=new T.OrthographicCamera(-size*w/h/2,size*w/h/2,size/2,-size/2,.01,40)
   const a=new T.Vector3(x,y,z)
   cam.position.setFromSphericalCoords(distance,Math.PI/2-pitch*rad,-yaw*rad).add(a)
   cam.lookAt(a)
   r.render(scene,cam)
   return r.domElement
 }
 if(mode==="test")return (await import("./motion.mjs")).motion(p)
 if(mode==="sample"){ const q=await import("./sheets.mjs");await q.hands(p,stand,render,scene);await q.standing(p,stand,render,scene);return }
 const save=(name,cv)=>window.save(name+'.jpg',cv.toDataURL('image/jpeg',.95))
 if(mode==='overlay'){for(const type of ['face','body']) await overlay(render,stand,type,[0,45,90,180],mode);return}
 if(mode==="sheets"){const q=await import("./sheets.mjs");await q.hands(p,stand,render,scene);await q.standing(p,stand,render,scene);await q.cast(scene,sun,p,stand,render);await q.expressions(p,stand,render,scene);return}
 stand()
 for (const a of [0,45,90,180]){
   await save('f'+a,render(496,730,1.563,.4,a))
   await save('b'+a,render(450,800,.89,1.967,a))
 }
}

async function overlay(render,stand,type,angles,mode) {
 const face=type==='face', w=face?422:338,h=face?520:606
 const sheet=document.createElement('canvas')
 sheet.width=3*w;sheet.height=h*angles.length
 const c=sheet.getContext('2d')
 for (const [i,a] of angles.entries()){
  const img=new Image()
  img.src='/art/sorikomi3d/spin/'+type+'/'+String(a).padStart(3,'0')+'.png'
  await img.decode()
  stand(a===0?-.444:a===45?-.325:a===90?-.265:-.26,a===0?{}:{smug:.9})
  const m=render(w*2,h*2,face?1.634:.89,face?.362:1.967,a,0,face?(a===90?.003:.01):0)
  for(let j=0;j<3;j++){
   const x=j*w, y=i*h
   if(j<2){
    const dh=face?h*1.46:h,dw=dh*1080/1920
    c.save(); c.beginPath(); c.rect(x,y,w,h); c.clip()
    c.drawImage(img,x+(w-dw)/2,y-(face?85:0),dw,dh); c.restore()
   }
   c.globalAlpha=j===1?.5:1
   if(j>0)c.drawImage(m,x,y,w,h)
   c.globalAlpha=1
  }
 }
 await window.save('overlay_'+type+'.jpg',sheet.toDataURL('image/jpeg',.955))
}
