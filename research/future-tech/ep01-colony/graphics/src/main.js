import * as T from '../vendor/three.module.js'
import {landscape} from './land.js'

export function setup(preview){
const canvas=document.querySelector('canvas')
const renderer=preview || new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true})
renderer.setSize(1920,1080,false)
renderer.debug.onShaderError=(gl,p,v,f)=>{window.__error=[gl.getProgramInfoLog(p),gl.getShaderInfoLog(v),gl.getShaderInfoLog(f)].join(' ')}
const scene=new T.Scene(), camera=new T.PerspectiveCamera(42,16/9,.02,500)
const colony=new T.Group(), outside=new T.Group(), inside=new T.Group()
scene.add(colony)
colony.add(outside,inside)
const pi=Math.PI, V=(...a)=>new T.Vector3(...a)
let seed=183
function rand(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
function texture(w,h,paint){
  const c=document.createElement('canvas')
  c.width=w;c.height=h
  paint(c.getContext('2d'),w,h)
  const map=new T.CanvasTexture(c)
  map.colorSpace=T.SRGBColorSpace
  return map
}
const flat=(color,options)=>new T.MeshBasicMaterial({color,...options})
const metal=(color,options)=>new T.MeshPhongMaterial({color,specular:0x637581,shininess:27,...options})
function add(parent,geometry,material,x=0,y=0,z=0){
  const obj=new T.Mesh(geometry,material)
  obj.position.set(x,y,z)
  parent.add(obj)
  return obj
}
const sun=new T.DirectionalLight(0xfff0d4,2.35)
sun.position.set(5,8,-2)
scene.add(sun,new T.HemisphereLight(0xdbeaff,0x668aba,1.48))
scene.background=new T.Color(0x030712)
const points=[]
for(let i=0;i<13000;i++)points.push(V(rand()-.5,rand()-.5,rand()-.5).normalize().multiplyScalar(360))
scene.add(new T.Points(new T.BufferGeometry().setFromPoints(points),new T.PointsMaterial({size:1.45,sizeAttenuation:false,color:0xbad7fa,transparent:true,opacity:.72,fog:false})))
for(const moon of [false,true]){
  const map=texture(512,256,(c,w,h)=>{
    c.fillStyle=moon?'#ccc7bd':'#246eae';c.fillRect(0,0,w,h)
    for(let i=0;i<3800;i++){
      const x=rand()*w,y=rand()*h
      c.fillStyle=moon?'#49464627':i<1400?'#8da57877':'#ffffff70'
      if(!moon && i<1400 && Math.sin(x*.05)+Math.sin(y*.06+x*.023)+Math.cos(x*.09-y*.04)<1)continue
      c.beginPath();c.ellipse(x,y,rand()*13,rand()*4,Math.sin(y*.06)*.45,0,2*pi);c.fill()
    }
  })
  const planet=add(scene,new T.SphereGeometry(moon?1.25:6,48,32),metal(0xffffff,{map,fog:false}))
  planet.position.copy(V(moon?-.98:-.85,moon?-.39:-.31,-.46).normalize().multiplyScalar(210))
}

// Kilometres. The cylinder axis is X. Each sector spans 60 degrees.
const steel=metal(0xb9cad2),dark=metal(0x425566),brass=metal(0xd59753)
const cube=new T.BoxGeometry()
function box(parent,m,x,y,z,w,h,d){
  const b=add(parent,cube,m,x,y,z);b.scale.set(w,h,d);return b
}
function band(parent,m,r,len,start=0,span=2*pi,x=0){
  // After the Z turn, cylinder theta maps to (y,z)=(sin theta,cos theta).
  const g=new T.CylinderGeometry(r,r,len,Math.round(120*span/(2*pi)),len>30?96:1,true,pi/2-start-span,span)
  const b=add(parent,g,m,x);b.rotation.z=pi/2;return b
}
function panels(glass){
  return texture(1024,256,(c,w,h)=>{
    for(let i=0;i<64;i++)for(let j=0;j<12;j++){
      const a=rand()*20
      c.fillStyle=glass?'rgb(35,'+(99+a)+','+(135+a)+')':'rgb('+(143+a)+','+(157+a)+','+(164+a)+')'
      c.fillRect(i*16,j*22,16,22)
      c.fillStyle='#13293e77';c.fillRect(i*16,j*22,1,22);c.fillRect(i*16,j*22,16,1)
      if(!glass&&rand()<.24){c.fillStyle='#394d5a';c.fillRect(i*16+2,j*22+4,10,4)}
    }
  })
}
const hull=metal(0xffffff,{map:panels(false)}),glass=metal(0xffffff,{map:panels(true),specular:0xb5f6ff})
const sky=flat(0xb4e7ff,{side:T.BackSide})
const mirrorMap=texture(2048,256,(c,w,h)=>{
  const grad=c.createLinearGradient(0,0,w,h*3)
  ;['#315574','#90c3df','#fdf9de','#8dbad8','#385477','#abcfe6'].forEach((s,i)=>grad.addColorStop(i/5,s))
  c.fillStyle=grad;c.fillRect(0,0,w,h)
  c.fillStyle='#213a5588'
  for(let x=0;x<w;x+=64)c.fillRect(x,0,3,h)
  for(let y=0;y<h;y+=32)c.fillRect(0,y,w,2)
})
let entrance
const mirror=flat(0xffffff,{map:mirrorMap,side:T.DoubleSide})
for(let i=0;i<6;i++){
  const angle=i*pi/3
  const sector=band(outside,i%2?hull:glass,3.2,32,angle-pi/6,pi/3)
  if(i===0)entrance=sector
  const frame=new T.Group();colony.add(frame);frame.rotation.x=angle+pi/6
  box(frame,steel,0,3.2,0,32,.19,.15)
  box(frame,brass,0,3.31,0,32,.05,.055)
  if(i%2)continue
  band(inside,sky,3.22,32,angle-pi/6,pi/3)
  const hinge=new T.Group();outside.add(hinge);hinge.rotation.x=angle
  const wing=new T.Group();hinge.add(wing);wing.position.set(-15.8,3.62,0);wing.rotation.z=.31
  const sheet=add(wing,new T.PlaneGeometry(32,3.45),mirror,16)
  sheet.rotation.x=-pi/2
  for(const z of [-1.75,1.75]){
    box(wing,steel,16,0,z,32,.15,.09)
    box(hinge,brass,-15.8,3.2,z,.42,1.35,.26)
  }
  for(let j=0;j<=32;j+=4)box(wing,dark,j,0,0,.09,.16,3.55)
}
for(let j=-16;j<=16;j++){
  band(outside,j%4?dark:steel,3.34,j%4?.046:.22,0,2*pi,j)
  if(j%4===0)band(outside,brass,3.35,.055,0,2*pi,j)
  band(inside,steel.clone(),3.135,.028,0,2*pi,j).material.side=T.BackSide
}
for(const sign of [-1,1]){
  for(const [r,x,m] of [[3.28,16,dark],[3.07,16.1,steel],[2.8,16.18,hull],[1.45,16.26,dark],[1.28,16.34,brass],[1.1,16.4,steel],[.72,16.5,dark]]){
    add(colony,new T.CylinderGeometry(r,r,.16,96),m,x*sign).rotation.z=pi/2
  }
  for(let i=0;i<24;i++){
    const a=i*pi/12
    box(outside,steel,sign*16.3,2.1*Math.cos(a),2.1*Math.sin(a),.12,1.47,.085).rotation.x=a
  }
}
landscape(inside,rand,texture,band)
// Soft shafts from the upper strip of glazing.
const rays=texture(128,256,(c,w,h)=>{
  for(let x=0;x<w;x++){
    const g=c.createLinearGradient(0,0,0,h)
    g.addColorStop(0,'#fffbe6')
    g.addColorStop(1,'#fffbe600')
    c.globalAlpha=Math.sin(pi*x/w)**2*(.55+rand()*.45)
    c.fillStyle=g;c.fillRect(x,0,1,h)
  }
})
const beam=flat(0xfff7cb,{map:rays,transparent:true,opacity:.24,depthWrite:false,side:T.DoubleSide})
for(let x=-14;x<=14;x+=2.6){
  const shaft=add(inside,new T.PlaneGeometry(2.85,6.2),beam,x,0,0)
  shaft.rotation.y=pi/2
  shaft.rotation.z=.12
}
const haze=new T.FogExp2(0xb8def1,.115)
return function draw(t){
  const angle=t*2*pi/114
  colony.rotation.x=angle
  const local=t>=10
  inside.visible=t>=10
  outside.visible=t<11.8
  entrance.visible=t<10
  scene.fog=t>=10?haze:null
  const u=t>=15?Math.min(1,(t-15)/5):t%5/5
  let eye,target,fov
  if(t<5){
    eye=V(32-9*u,29,30+5*u);target=V(1,-2.8,0);fov=43
  }else if(t<10){
    eye=V(23-6*u,8,11);target=V(7,2,0);fov=49
  }else if(t<15){
    eye=V(-9.15+5*u,5.7-7.7*u,.42);target=V(-7+10*u,-3.15,0);fov=72
  }else{
    eye=V(-5+1.5*u,-2.97,.04);target=V(1,-.6+2*u,-1.1+2*u);fov=80
  }
  camera.up.set(0,1,0)
  if(local)for(const v of [eye,target,camera.up])v.applyAxisAngle(V(1,0,0),angle)
  camera.position.copy(eye);camera.lookAt(target)
  camera.fov=fov;camera.updateProjectionMatrix()
  renderer.render(scene,camera)
}
}
