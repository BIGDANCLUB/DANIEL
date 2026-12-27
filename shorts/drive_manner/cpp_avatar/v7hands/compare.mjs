// Original artwork and direct WebGL captures. The first five columns share
// the same vertical framing per gesture, with the wrist as the anchor.
import * as T from 'three'
import {perform,stills,reachHand} from './performance.mjs'
const V=(...x)=>new T.Vector3(...x)
const W=400,H=464,G=6,B=110,A=86
const names=['open','back','point','peace','fist','cover','wheel']
const labels=['手のひら','手の甲','指さし','ピース','軽く握る','口もと','ハンドル']
const crops=[[202,365,335],[605,365,335],[954,365,335],[1323,365,324],[245,865,256]]
function cropFit(ctx,img,cx,cy,length,x,y){
 const r=length/334
 ctx.drawImage(img,cx-r*W/2,cy-365*r,W*r,H*r,x,y,W,H)
}
function drawStudy(st,version,k){
 const name=names[k]
 const {b,renderer,driver,setBare,capture,head,spec,car}=st
 const cam=new T.OrthographicCamera(-.1,.1,.1,-.1,.04,.6)
 renderer.setSize(W*2,H*2,false)
 function focus(center,span,eye=V(0,0,1)){
   cam.left=-span*.5;cam.right=-cam.left;cam.top=span*.5*H/W;cam.bottom=-cam.top
   cam.position.copy(center).addScaledVector(eye.normalize(),.3)
   cam.lookAt(center);cam.updateProjectionMatrix()
 }
 if(k<5){
   st.showShape(name==='back'?'open':name)
   const wrist=b('rightHand').getWorldPosition(V())
   const dir=k===1?180:k===4?10:0
   const eye=V(Math.sin(dir*Math.PI/180),0,Math.cos(dir*Math.PI/180))
   let high=-Infinity
   driver.S.traverse(o=>{
     if(!o.isSkinnedMesh||!o.name.includes('arms')||!o.name.endsWith('_2'))return
     const v=V();o.skeleton.update()
     for(let i=0;i<o.geometry.attributes.position.count;i++){
       if(o.geometry.attributes.position.getX(i)>-.558)continue
       o.getVertexPosition(i,v).applyMatrix4(o.matrixWorld)
       high=Math.max(high,v.y-wrist.y)
     }
   })
   const m=high/334
   focus(wrist.clone().add(V(0,m*(365-H/2),0)),W*m,eye)
   cam.near=.19;cam.far=.40;cam.updateProjectionMatrix()
 }else if(name==='cover'){
   setBare(false)
   if(version===7)perform(driver,spec,head,stills.cover)
   else driver.pose({t:0,look:[.04,0,0],act:(hd,q,shape)=>{
     reachHand(b,hd,'right',[[-.104,head.y-.10,head.z+.164],[-.7,-1,1],[.665,.75,-.16],[-.72,.65,-.26]])
     shape('right','soft')
   }})
   const wrist=b('rightHand').getWorldPosition(V())
   const r=version===7?1:1.25
   focus(wrist.clone().addScaledVector(V(.048,.028,0),r),.139*r)
 }else{
   if(version===7)perform(driver,spec,head,.1)
   else driver.pose({t:0})
   setBare(true)
   car.getObjectByName('SteeringWheel').traverse(o=>o.layers.set(0))
   const center=V(...spec.steering_center)
   const aim=center.clone().add(version===7?V(-.086,.144,-.05):V(-.103,.097,-.065))
   focus(aim,version===7?.136:.173,V(.42,-.19,1))
   cam.near=.18;cam.far=.49;cam.updateProjectionMatrix()
 }
 return capture(cam)
}
export async function compare(setup){
 const img=new Image()
 img.src='/cpp_avatar/v7hands/ref/hands.png'
 await img.decode()
 const cv=document.createElement('canvas')
 cv.width=B+7*(W+G);cv.height=A+3*(H+G)
 const ctx=cv.getContext('2d')
 ctx.imageSmoothingQuality='high'
 ctx.fillStyle='#edf0f4';ctx.fillRect(0,0,cv.width,cv.height)
 function label(text,x,y,size,color){
  ctx.fillStyle=color;ctx.font='600 '+size+'px "Noto Sans CJK JP",sans-serif'
  ctx.textBaseline='middle';ctx.textAlign='center';ctx.fillText(text,x,y)
 }
 for(let row=0;row<3;row++){
  const y=A+row*(H+G)
  ctx.fillStyle=['#48556a','#697687','#87384b'][row]
  ctx.fillRect(G,y,B-2*G,H)
  label(['見本','v6','v7'][row],B/2,y+H/2,30,'white')
  const st=row?await setup('v'+(5+row)):null
  for(let i=0;i<7;i++){
   const x=B+i*(W+G)
   ctx.fillStyle='white';ctx.fillRect(x,y,W,H)
   if(!row){
     label(labels[i],x+W/2,A/2,28,'#253247')
     if(i<5)cropFit(ctx,img,...crops[i],x,y)
     else if(i===5)ctx.drawImage(img,463,532,392,454,x,y,W,H)
     else ctx.drawImage(img,1034,535,398,461,x,y,W,H)
   }else{
     ctx.drawImage(drawStudy(st,5+row,i),x,y,W,H)
   }
  }
  if(st){st.renderer.dispose();st.renderer.forceContextLoss()}
 }
 await save('out/compare.jpg',cv.toDataURL('image/jpeg',.975))
}
