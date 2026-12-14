import {frame,table,actors,unit} from './view.mjs'
import {contactTester} from './contact.mjs'
import * as T from 'three'

function bounds(scene){
  const v=new T.Vector3(),box=new T.Box3()
  scene.traverse(o=>{
    if(!o.isSkinnedMesh)return
    for(let i=0;i<o.geometry.attributes.position.count;i++){
      o.getVertexPosition(i,v)
      box.expandByPoint(v.applyMatrix4(o.matrixWorld))
    }
  })
  return {heightM:box.max.y-box.min.y,min:box.min.toArray(),max:box.max.toArray()}
}
export function checkRest(kind){
  const {scene,vrm,gltf}=actors[kind]
  frame({kind,showT:true})
  const metrics=bounds(scene)
  const expressions=Object.keys(gltf.parser.json.extensions?.VRMC_vrm?.expressions?.preset||{})
  if(vrm){
    const morphs={}
    for(const name of Object.keys(vrm.expressionManager.expressionMap)){
      frame({kind,showT:true,exp:{[name]:1}})
      let change=0
      scene.traverse(o=>{
        o.morphTargetInfluences?.forEach((weight,i)=>{
          if(weight>0){
            const a=o.geometry.morphAttributes.position[i]
            for(let j=0;j<a.count;j++)change=Math.max(change,weight*Math.hypot(a.getX(j),a.getY(j),a.getZ(j)))
          }
        })
      })
      if(!(change>0))throw Error('No effect '+name)
      morphs[name]=change
    }
    return {metrics,expressions,morphPeakM:morphs}
  }
  return {metrics}
}
export function checkMotion(kind,selected,delta=1){
  const {scene,vrm,gltf,clips,takes,dish,mount}=actors[kind]
  table.updateMatrixWorld(true)
  const intersect=contactTester(gltf,table,dish)
  const results={}
  let count=0
  for(const key of Object.keys(takes?takes.takes:clips)){
    if(selected&&!selected.includes(key))continue
    const last=takes?takes.takes[key].frames:Math.round(clips[key].getClip().duration*30)
    const summary={frames:0,pairs:[],hits:{},maxAngle:0,shoeErrorMm:0}
    const bones=[]
    scene.traverse(o=>{if(o.isBone||o.isObject3D&&o.name==='hips')bones.push(o)})
    const prev=new Map(),times=[]
    for(let i=0;i<last;i+=delta)times.push(i)
    times.push(last)
    let minHand=Infinity,dishDrift=0
    for(const i of times){
      frame({kind,take:key,time:i/30})
      count++;summary.frames++
      for(const o of bones){
        if(!Number.isFinite(o.matrixWorld.determinant()))throw Error('Invalid matrix')
        if(prev.has(o)){
          const angle=prev.get(o).angleTo(o.quaternion)*180/Math.PI
          if(angle>summary.maxAngle){
            summary.maxAngle=angle
            summary.maxJoint=o.name
            summary.maxFrame=i
          }
        }
        prev.set(o,o.quaternion.clone())
      }
      const {pairs,hits,ground}=intersect(key,delta>1)
      summary.pairs=pairs
      for(const [k,v] of Object.entries(hits)){
        const z=summary.hits[k]??={count:0,first:i}
        z.count++;z.last=i
        if(delta>1)z.example=v
      }
      summary.shoeErrorMm=Math.max(summary.shoeErrorMm,Math.abs(ground.shoes-1234)*unit*1000)
      if(key==='Place'){
        minHand=Math.min(minHand,(695-ground.hand)*unit*1000)
        if(i>=49)dishDrift=Math.max(dishDrift,mount.position.distanceTo(new T.Vector3(0,539*unit,278.2*unit)))
      }
    }
    if(key==='Place'){
      summary.minHandAboveTableMm=minHand
      summary.dishPositionErrorMm=dishDrift*1000
    }
    results[key]=summary
  }
  return {count,results}
}
