import * as T from 'three'
import {load,stage,finish} from '../look/studio.mjs'

export async function run({views = {front:0,34:34,side:90,back:180}, size=760, ss=1, body=false, glow=.065, shadow=true, wire=false, at=209, range=432, dest='', hide='', wireOnly='', look=true, preview=false, variant='a', assembled=''}) {
 const r = new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
 r.setSize(size*ss,size*ss)
 r.shadowMap.enabled = shadow && !wire
 r.shadowMap.type=shadow==='vsm'?T.VSMShadowMap:T.PCFShadowMap
 const scene=new T.Scene()
 const {key}=stage(scene,['#fcfafd','#e3e6f4'])
 if(shadow!=='vsm' && shadow!=='pcf') {
 key.shadow.mapSize.set(1536,1536)
 key.target.position.set(0,1.5,0)
 Object.assign(key.shadow.camera,{left:-.28,right:.28,top:.28,bottom:-.33})
 key.shadow.camera.updateProjectionMatrix()
 key.shadow.normalBias=.0012
 key.shadow.bias=-.00007
 }
 const suffix=variant==='b'?'_b':''
 const modelFile=assembled || (preview?'out/.preview.glb':'head'+suffix+'.glb')
 const {S,info,vrm} = await load(r,'/cpp_avatar/v8/head/'+modelFile,look&&!wire)
 if(info.miss?.length)console.log('missing',JSON.stringify(info.miss))
 scene.add(S)
 const sources=[S]
 if(body){
  sources.push((await load(r,'/cpp_avatar/v8/body/body.glb',look)).S)
  scene.add(sources.at(-1))
 }
 if(hide)S.traverse(o=>{if(o.isMesh&&new RegExp(hide).test(o.name))o.visible=false})
 const deformedLines=[]
 if(wire) {
  const edges=await (await fetch('/cpp_avatar/v8/head/out/'+(preview?'.preview.json':'.edges'+suffix+'.json'))).json(), parts=[]
  S.traverse(o=>{if(o.isMesh)parts.push(o)})
  for(const o of parts){
   o.material=new T.MeshStandardMaterial({color:0xeaf0ff,roughness:.96,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:1.1,polygonOffsetUnits:1.1})
   if(!o.visible || (wireOnly && !new RegExp(wireOnly).test(o.name)))continue
   const g=new T.BufferGeometry()
   g.setAttribute('position',o.geometry.attributes.position.clone())
   deformedLines.push([o,g])
   g.setIndex(edges[o.name].flat())
   o.add(new T.LineSegments(g,new T.LineBasicMaterial({color:0x182643})))
  }
 }
 const pics={}
 for (let [name,opts] of Object.entries(views)){
  if(typeof opts==='number')opts={angle:opts}
  const {angle=0,tilt=0,face={},x=0,z=0,pose={}}=opts
  for (const model of sources){
    model.traverse(o=>{
      if(o.isBone) o.rotation.set(...(pose[o.name]??[0,0,0]))
    })
    model.updateMatrixWorld(true)
  }
  S.traverse(o=>{
   if(!o.morphTargetDictionary)return
   o.morphTargetInfluences.fill(0)
   for(const [key,val] of Object.entries(face)){
    const i=o.morphTargetDictionary[key]
    if(i!==undefined)o.morphTargetInfluences[i]=val
   }
  })
  if(vrm?.expressionManager){
   const manager=vrm.expressionManager
   manager.resetValues()
   for(const [key,val] of Object.entries(face))manager.setValue(key,val)
   manager.update()
  }
  // Draw the stored Blender edges at the deformed control positions too.
  const v=new T.Vector3()
  for (const [obj,g] of deformedLines) {
    const attr=g.attributes.position
    for (let i=0;i<attr.count;i++) {
      obj.getVertexPosition(i,v)
      attr.setXYZ(i,v.x,v.y,v.z)
    }
    attr.needsUpdate=true
    g.computeBoundingSphere()
  }
  const h=(opts.range??range)*.00068/2
  const camera=new T.OrthographicCamera(-h,h,h,-h,.1,8)
  const a=angle*Math.PI/180,b=tilt*Math.PI/180,c=new T.Vector3(x,1.657-((opts.at??at)-9)*.00068,z)
  camera.position.set(Math.sin(a)*Math.cos(b),Math.sin(b),Math.cos(a)*Math.cos(b)).multiplyScalar(4).add(c)
  camera.lookAt(c)
  if(opts.roll)camera.rotateZ(-T.MathUtils.degToRad(opts.roll))
  r.render(scene,camera)
  const canvas=finish(r.domElement,size,size,wire?0:glow)
  const blob=await canvas.convertToBlob({type:'image/jpeg',quality:.975})
  pics[dest+name+(wire?'_wire':'')+'.jpg']=await new Promise(res=>{const f=new FileReader();f.onload=()=>res(f.result);f.readAsDataURL(blob)})
 }
 console.log('elapsed',Math.round(performance.now()/100)/10,'s')
 return pics
}
