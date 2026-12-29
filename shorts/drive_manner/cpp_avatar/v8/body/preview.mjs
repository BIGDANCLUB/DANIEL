import * as T from 'three'
import {stage,load} from '../look/studio.mjs'
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
import {showQuads} from './quad.mjs'
import {adjustStandingTake} from './legacy.mjs'
import {dress} from "./pose.mjs"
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
async function original(){
 const img=new Image();img.src='../cpp_avatar/v8/ref/orig_turnaround.png';await img.decode()
 const g=sheet(img.width,img.height);g.drawImage(img,0,0)
 return g
}
export async function run(args){
 const quick=args.includes('quick'), r=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true})
 r.setClearColor(0x000000,0);r.shadowMap.enabled=!quick;r.shadowMap.type=T.PCFSoftShadowMap
 const scene=new T.Scene(),{key,back,fill}=stage(scene)
 key.shadow.mapSize.set(2048,2048);key.shadow.intensity=.56
 scene.background=null
 for(const o of [...scene.children])if(o.material?.isShadowMaterial)scene.remove(o)
 const {S,info}=await load(r,'/cpp_avatar/v8/body/body.glb')
 console.log('missing styles',JSON.stringify(info.miss))
 scene.add(S)
 const b=n=>S.getObjectByName(n)
 const {spec,take}=await (await fetch('/frame.json')).json()
 const pose=mode=>dress(S,spec,take,mode)
 pose('rest')
 function shoot(w,h,angle,pitch,at,size,ss=1){
  const cam=new T.OrthographicCamera(-w*size/h/2,w*size/h/2,size/2,-size/2,.01,10)
  const d=V(Math.sin(angle*rad)*Math.cos(pitch*rad),Math.sin(pitch*rad),Math.cos(angle*rad)*Math.cos(pitch*rad))
  cam.position.copy(d.multiplyScalar(2.8).add(V(...at)));cam.lookAt(...at)
  const rot=(x,y,z)=>V(x,y,z).applyAxisAngle(V(0,1,0),angle*rad)
  const stationary=args.includes('knit')
  key.position.copy(stationary?V(-1.3,3,2.6):rot(-1.3,pitch<-35?-1.6:3.0,2.6));back.position.copy(stationary?V(1.8,2.2,-2.4):rot(1.8,2.2,-2.4))
  r.setSize(w*ss,h*ss);r.render(scene,cam)
  return r.domElement
 }
 function detail(k,w,h,angle,pitch,at,size){
  const a=sheet(w,h);paint(a,shoot(w,h,angle,pitch,at,size,quick?1:1.5),false)
  return save(k,a)
 }
 if(args.includes('knit')){
  const w=580,h=780,g=sheet(3*w,h)
  for(const [j,a] of [0,33,-37].entries()){
   const p=sheet(w,h)
   paint(p,shoot(w,h,a,4,[0,1.2,0],.482,quick?1:1.5),false)
   g.drawImage(p.canvas,w*j,0)
  }
  await save('knit',g)
  r.dispose();return
 }
 if(args.includes('takes')){
  const w=470,h=1000,g=sheet(4*w,h)
  for(const [j,name] of ['Waiting','Walk','Turn','RaiseHand'].entries()){
   pose('T')
   for(const [key,q] of take.study[name])b(key).quaternion.fromArray(q)
   adjustStandingTake(S,name)
   S.updateMatrixWorld(true)
   const p=sheet(w,h)
   paint(p,shoot(w,h,[12,44,-4,15][j],5,[0,.762,0],1.626,quick?1:1.5),true)
   g.drawImage(p.canvas,w*j,0)
  }
  await save('takes',g);pose('rest')
  if(!args.includes('also')){r.dispose();return}
 }
 if(args.includes('motion')){
  const w=528,h=850,g=sheet(5*w,h)
  const ang=72*rad,el=5*rad
  const X=V(Math.cos(ang),0,-Math.sin(ang))
  const Y=V(-Math.sin(ang)*Math.sin(el),Math.cos(el),-Math.cos(ang)*Math.sin(el))
  for(let k=0;k<5;k++){
   pose('rest/chair/'+k+'/4')
   // The rig keeps its hip bone fixed. Track the sole instead, so the
   // viewer can directly compare the floor line from frame to frame.
   const point=V()
   let left=Infinity,right=-Infinity,base=Infinity
   S.traverse(o=>{
    if(!o.isMesh||o.userData.line)return
    for(let i=0;i<o.geometry.attributes.position.count;i++){
     o.getVertexPosition(i,point).applyMatrix4(o.matrixWorld)
     const x=X.dot(point)
     left=Math.min(left,x);right=Math.max(right,x);base=Math.min(base,Y.dot(point))
    }
   })
   const center=X.clone().multiplyScalar((left+right)*.5).addScaledVector(Y,base+.704)
   const p=sheet(w,h)
   paint(p,shoot(w,h,72,5,center.toArray(),1.50,quick?1:1.5),true)
   g.drawImage(p.canvas,w*k,0)
  }
  await save('motion',g);pose('rest')
  if(!args.includes('also')){r.dispose();return}
 }
 if(args.includes('fit')){
  const c=sheet(1800,1350)
  for(const [i,m] of ['drive','rest','raise'].entries())for(const [j,a] of [42,94,145].entries()){
   pose(m)
   const z=sheet(600,450)
   paint(z,shoot(600,450,a,1,[.103,1.291,.001],.238,quick?1:1.5),false)
   c.drawImage(z.canvas,600*j,450*i)
  }
  await save('fit',c)
  pose('rest')
  if(!args.includes('also')){r.dispose();return}
 }
 if(args.includes('wire')){
  showQuads(S)
  for(const [name,a] of [['front',0],['34',37],['side',90],['back',180]]){
   await detail(name+'_wire',870,1970,a,4.7,[0,.725,0],1.514)
  }
  const grid=sheet(2040,1540)
  const panel=(x,y,w,h,m,...camera)=>{
   pose(m)
   const z=sheet(w,h)
   paint(z,shoot(w,h,...camera,quick?1:1.5),false)
   grid.drawImage(z.canvas,x,y)
  }
  panel(0,0,2040,540,'T',0,7,[0,1.257,0],.394)
  panel(0,540,940,500,'T',8,76,[.612,1.316,0],.109)
  panel(940,540,1100,500,'rest',11,8,[0,1.064,.072],.136)
  panel(0,1040,1110,500,'chair',69,9,[0,.937,.238],.407)
  panel(1110,1040,930,500,'rest',0,8,[0,.101,.044],.248)
  await save('wire',grid)
  r.dispose();return
 }
 if(args.includes('T')){
  pose('T')
  await detail('T',1536,1536,0,3,[0,.718,0],1.509)
  pose('rest')
 }
 if(args.includes('poses')){
  const wheel=new T.Mesh(new T.TorusGeometry(spec.steering_radius,.0168,28,128),new T.MeshStandardMaterial({color:0x282839,roughness:.47}))
  wheel.position.fromArray(spec.steering_center).sub(V(...spec.driver_hip)).add(b('hips').position)
  wheel.quaternion.setFromUnitVectors(V(0,0,1),V(...spec.steering_axis))
  wheel.castShadow=true;wheel.receiveShadow=true
  const seat=new T.Mesh(new RoundedBoxGeometry(.475,.07,.375,5,.03),new T.MeshStandardMaterial({color:0x8d9cbc,roughness:.87}))
  seat.position.set(0,.836,.088)
  scene.add(wheel,seat)
  function figure(g,x,y,w,h,m,ang,pitch,at,size){
   pose(m)
   wheel.visible=m==='drive';seat.visible=m==='chair'||m==='drive'
   const p=sheet(w,h);paint(p,shoot(w,h,ang,pitch,at,size,quick?1:1.5),false)
   g.drawImage(p.canvas,x,y)
  }
  const poses=sheet(1950,1050)
  figure(poses,0,0,600,1050,'raise',23,7,[0,.94,0],2.02)
  figure(poses,600,0,675,1050,'chair',66,6,[0,.938,.26],1.24)
  figure(poses,1275,0,675,1050,'drive',42,12,[0,.93,.27],1.24)
  await save('poses',poses)
  const hands=sheet(1490,1170)
  figure(hands,0,0,745,585,'open',0,89,[.62,1.315,.001],.123)
  figure(hands,745,0,745,585,'open',0,-89,[.62,1.315,.001],.123)
  figure(hands,0,585,745,585,'drive',28,17,[.091,1.358,.481],.143)
  figure(hands,745,585,745,585,'drive',113,53,[.087,1.357,.474],.157)
  await save('hands',hands)
  scene.remove(wheel,seat);pose('rest')
  if(!args.includes('also')){r.dispose();return}
 }
 if(args.includes('cloth')){
  const g=sheet(960,1080)
  for(const [i,p] of [[0,[13,5,[0,1.361,0],.143]],[1,[8,6,[0,1.072,.055],.139]]]){
   const z=sheet(960,540)
   paint(z,shoot(960,540,...p,quick?1:1.5),false)
   g.drawImage(z.canvas,0,i*540)
  }
  await save('cloth',g)
  await detail('boots',920,610,31,11,[0,.10,.045],.254)
 }
 if(args.includes('together')){
  const head=(await load(r,args.includes('head_b')?'/cpp_avatar/v8/head/head_b.glb':'/cpp_avatar/v8/head/head.glb')).S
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
   const inside=sheet(w,h);inside.drawImage(src,0,0,w,h)
   inside.globalCompositeOperation='destination-in'
   for(const [x,y] of [[1,0],[-1,0],[0,1],[0,-1]])inside.drawImage(src,x*h/500,y*h/500,w,h)
   mask.globalCompositeOperation='destination-out'
   mask.drawImage(inside.canvas,0,0)
   overlay.globalAlpha=.44;overlay.drawImage(src,ox,oy,W,H)
   overlay.globalAlpha=.94;overlay.drawImage(mask.canvas,ox,oy,W,H)
  }
 }
 await save('overlay',overlay)
 r.dispose()
}
