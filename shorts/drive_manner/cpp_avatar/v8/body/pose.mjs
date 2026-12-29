/* Actual steering rig and finger targets used by v7. Units here are metres. */
import * as T from 'three'
import {reach} from '../../../dm006/film/props.mjs'
import {wheelGoal} from '../../v7hands/grip.mjs'
import {reachHand} from '../../v7hands/performance.mjs'
import {applyShape} from '../../v7hands/shapes.mjs'

export function dress(root,spec,take,mode){
 if(mode.includes('/')){
  const [from,to,j,count]=mode.split('/'),t=Number(j)/Number(count)
  dress(root,spec,take,from)
  const bones=[],shapes=[]
  root.traverse(o=>{
   if(o.isBone)bones.push([o,o.quaternion.clone()])
   if(o.morphTargetInfluences&&!o.userData.line)shapes.push([o,o.morphTargetInfluences.slice()])
  })
  dress(root,spec,take,to)
  for(const [o,q] of bones)o.quaternion.copy(q.slerp(o.quaternion,t))
  for(const [o,v] of shapes)for(const [k,w] of v.entries())o.morphTargetInfluences[k]=w*(1-t)+o.morphTargetInfluences[k]*t
  root.updateMatrixWorld(true)
  return
 }
 const b=n=>root.getObjectByName(n), frame=new T.Group(),V=(...v)=>new T.Vector3(...v)
 root.traverse(o=>{if(o.isBone)o.quaternion.identity();o.morphTargetInfluences?.fill(0)})
 const hips=b('hips').position.clone()
 const chair=mode==='chair',drive=mode==='drive'
 if(mode==='spoon'){
  for(const [n,values] of take.spoon)if(values.length===4)b(n)?.quaternion.fromArray(values)
 }
 if(drive){
  for(const [n,values] of take.tracks){
   if(/(Leg|Foot)$/.test(n))b(n).quaternion.fromArray(values,values.length===4?0:144)
  }
 }
 for(const [side,s] of [['left',1],['right',-1]]){
  if(drive){
   const go=(sd,d,...x)=>reach(root,frame,sd,hips.clone().add(V(...d)).toArray(),...x)
   reachHand(b,go,side,wheelGoal(side,spec))
   applyShape(b,side,'wheel')
  }else if(chair){
   b(side+'UpperLeg').rotation.x=-Math.PI/2;b(side+'LowerLeg').rotation.x=Math.PI/2
   b(side+'UpperArm').rotation.z=-s*1.27
   b(side+'LowerArm').rotation.y=-s*1.08
   applyShape(b,side,'open','soft',1,.33)
  }else if(mode==='raise'){
   b(side+'Shoulder').rotation.z=s*(s>0?.32:.045)
   b(side+'UpperArm').rotation.z=s*(s>0?.91:-1.16)
   b(side+'LowerArm').rotation.y=s>0?-.19:Math.PI/2
   applyShape(b,side,s>0?'wave':'soft')
  }else if(mode==='bend'){
   b(side+'LowerArm').rotation.y=-s*Math.PI/2
  }else if(mode==='rest'){
   const rad=Math.PI/180
   b(side+'Shoulder').rotation.z=-s*7*rad
   b(side+'UpperArm').rotation.set(0,-s*.047,-s*72*rad,'ZXY')
   b(side+'LowerArm').rotation.set(0,-s*.08,s*8.25*rad)
   b(side+'Hand').rotation.set(s*.08,0,-s*5*rad)
   applyShape(b,side,'cover','soft',.1)
   const q=['Metacarpal','Proximal','Distal'].map(j=>b(side+'Thumb'+j))
   q[0].rotation.set(.18,s*.031,-s*.052);q[1].rotation.set(0,s*.08,s*.033);q[2].rotation.set(0,s*.01,0)
  }else if(['open','soft','fist','wave','cover','point','peace'].includes(mode))applyShape(b,side,mode)
 }
 root.traverse(o=>{
  for(const [k,i] of Object.entries(o.morphTargetDictionary??{})){
   o.morphTargetInfluences[i]=Number(k==='seatDrape'&&(chair||drive||mode==='spoon')||k==='wheelGrip'&&drive||k==='spoonHold'&&mode==='spoon')
  }
 })
 root.updateMatrixWorld(true)
}
