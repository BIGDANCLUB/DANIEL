import * as T from 'three'
import {perform,cameraPose} from './performance.mjs'
export async function inspect(st,file){
 const {driver,b,spec,head,H}=st
 const V=(...x)=>new T.Vector3(...x)
 const center=V(...spec.steering_center),axis=V(...spec.steering_axis)
 const camera=new T.PerspectiveCamera(35,.8,.02,20)
 const frames=[],objs=[]
 const pt=V()
 driver.S.traverse(o=>{
  if(!o.isSkinnedMesh||!o.name.endsWith('_2')||!o.name.includes('arms'))return
  const g=o.geometry.attributes
  const id=[]
  for(let i=0;i<g.position.count;i++)if(g.position.getX(i)<-.558)id.push(i)
  objs.push({o,id})
 })
 if(objs.length!==1||objs[0].id.length<9000)throw Error('Hand mesh not found')
 const prev={}
 for(let f=0;f<240;f++){
  const t=f/30
  perform(driver,spec,head,t);cameraPose(camera,head,H,t,.8,false);camera.updateMatrixWorld()
  const clip=new T.Box3(),bone=b('rightHand')
  const bend=bone.quaternion.angleTo(new T.Quaternion())*180/Math.PI
  const metrics={}
  for(const n of ['UpperArm','LowerArm','Hand','MiddleDistal','ThumbDistal']){
    const node=b('right'+n)
    const q=node.getWorldQuaternion(new T.Quaternion())
    const v=node.getWorldPosition(V())
    metrics[n]=prev[n]?[v.distanceTo(prev[n].v)*1000,q.angleTo(prev[n].q)*180/Math.PI]:[0,0]
    prev[n]={q,v}
  }
  let gap=1e4,count=0,which=0
  for(const {o,id} of objs){
   o.skeleton.update()
   for(const k of id){
    o.getVertexPosition(k,pt).applyMatrix4(o.matrixWorld)
    clip.expandByPoint(pt.clone().project(camera))
    pt.sub(center)
    const x=pt.dot(axis)
    const r=pt.addScaledVector(axis,-x).length()-spec.steering_radius
    const d=(Math.hypot(r,x)-.0168)*1000
    if(d<gap)which=o.geometry.attributes.skinIndex.getX(k);gap=Math.min(gap,d)
    if(d<-.1)count++
   }
  }
  frames.push({f,t,bend,gap,count,which,clip:[...clip.min.toArray().slice(0,2),...clip.max.toArray().slice(0,2)],metrics})
 }
 console.log('motion check',JSON.stringify(frames.filter(r=>r.count>0).map(r=>[r.f,+r.gap.toFixed(2),r.count,r.which])))
 for(const n of Object.keys(prev)){
  console.log(n,...[0,1].map(i=>{const a=frames.sort((r,s)=>s.metrics[n][i]-r.metrics[n][i])[0];return [a.f,+a.metrics[n][i].toFixed(1)]}))
 }
 console.log('max bend',Math.max(...frames.map(r=>r.bend)), 'min x', Math.min(...frames.map(r=>r.clip[0])))
 const stats={
   frames:frames.length, fps:30,
   maxRightWristDegrees:Math.max(...frames.map(r=>r.bend)),
   minRightRimGapMm:Math.min(...frames.map(r=>r.gap)),
   rightHandOutsideFrame:frames.filter(r=>r.clip.some(v=>Math.abs(v)>1)).map(r=>r.f),
   rightHandRimPenetrationOver0_1mm:frames.filter(r=>r.count).map(r=>r.f)
 }
 await save(file,JSON.stringify(frames.sort((a,b)=>a.f-b.f),null,1))
 if(file==='work/final-inspect.json')await save('out/motion-check.json',JSON.stringify(stats,null,2))
 if(stats.rightHandOutsideFrame.length||stats.rightHandRimPenetrationOver0_1mm.length)throw Error(JSON.stringify(stats))
}
