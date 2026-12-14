import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {VRMLoaderPlugin} from '@pixiv/three-vrm'
import {staffPlayer} from './player.mjs'

import {makeDish,makeTable} from './cafe.mjs'
import {plate} from './background.mjs'
export const unit=1.72/1218
export const stage=new T.Scene()
export const camera=new T.OrthographicCamera(-1,1,1,-1,.001,12)
export const renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true})
export const actors={}
export const table=makeTable()
stage.add(table)
table.visible=false
export async function open(kind,buffer){
  const loader=new GLTFLoader()
  if(kind!=='glb')loader.register(p=>new VRMLoaderPlugin(p))
  const gltf=buffer?await loader.parseAsync(buffer,''):await loader.loadAsync('/asset/'+kind)
  const {scene,animations}=gltf,vrm=gltf.userData.vrm
  const mixer=new T.AnimationMixer(scene)
  const takes=kind==='vrm'?staffPlayer(gltf):null
  const clips=Object.fromEntries(animations.map(c=>[c.name,mixer.clipAction(c)]))
  scene.traverse(o=>{if(o.isMesh)o.frustumCulled=false})
  stage.add(scene)
  const mount=scene.getObjectByName('ServingPlate')
  const dish=mount&&makeDish()
  if(dish){mount.add(dish);dish.visible=false}
  const rest=[]
  scene.traverse(o=>{if(o.isBone)rest.push([o,o.quaternion.clone(),o.position.clone()])})
  actors[kind]={gltf,scene,mixer,clips,takes,vrm,dish,mount,rest}
  return {clips:animations.map(c=>[c.name,c.duration]),takes:takes?Object.keys(takes.takes):[],bones:vrm&&Object.keys(vrm.humanoid.humanBones),expressions:vrm&&Object.keys(vrm.expressionManager.expressionMap)}
}
export function frame({kind='glb',take,time=0,exp={},showT=false,props=true,override=false}={}){
  const {scene,mixer,clips,takes,vrm,dish,mount,rest}=actors[kind]
  table.visible=props&&take==='Place'
  if(dish)dish.visible=props&&(take==='Carry'||take==='Place')
  for(const a of Object.values(actors))a.scene.visible=a.scene===scene
  if(takes){
    if(showT)takes.release()
    else takes.seek(take||'Stand',time)
    if(override||Object.keys(exp).length){
      if(override)vrm.expressionManager.resetValues()
      for(const [k,v] of Object.entries(exp))vrm.expressionManager.setValue(k,v)
      vrm.expressionManager.update()
    }
  }else if(kind==='glb'){
    mixer.stopAllAction()
    for(const [o,q,p] of rest){o.quaternion.copy(q);o.position.copy(p)}
    scene.traverse(o=>{if(o.morphTargetInfluences)o.morphTargetInfluences.fill(0)})
    if(showT)scene.traverse(o=>{if(o.isBone)o.quaternion.identity()})
    if(take){
      const a=clips[take].reset().setLoop(T.LoopOnce,1)
      a.clampWhenFinished=true
      a.play()
      mixer.update(time)
    }
    scene.traverse(o=>{if(override&&o.morphTargetInfluences)o.morphTargetInfluences.fill(0);if(o.morphTargetDictionary)for(const [k,i] of Object.entries(o.morphTargetDictionary)){
        const value=exp[k]??(k.startsWith('blink')?exp.blink:null)
        if(value!=null)o.morphTargetInfluences[i]=value
    }})
  }
  scene.updateMatrixWorld(true)
  if(table.visible)table.updateShadow(mount.position.y)
}
export function view({w=720,h=800,span=206,x=0,y=108,z=0,a=0,pitch=0,bg=0xffffff}={}){
  const half=unit*span/2
  Object.assign(camera,{left:-half*w/h,right:half*w/h,top:half,bottom:-half})
  const look=new T.Vector3(x,1234-y,z).multiplyScalar(unit)
  camera.position.setFromSphericalCoords(4,(90-pitch)*Math.PI/180,a*Math.PI/180).add(look)
  camera.lookAt(look)
  camera.updateProjectionMatrix()
  if(renderer.domElement.width!==w||renderer.domElement.height!==h)renderer.setSize(w,h,false)
  stage.background=bg===null?null:bg==='cafe'?plate('cafe',w/h):bg.isTexture?bg:new T.Color(bg)
  renderer.render(stage,camera)
}
export function draw(opts){
  frame(opts)
  view(opts)
  return renderer.domElement.toDataURL().split(',')[1]
}

// Identical orthographic camera, floor, and scene scale for all three actors.
export function lineup(stand,minasePlayer){
  const {minase,kanamori,vrm}=actors
  frame({kind:'vrm',take:'Stand'})
  minasePlayer(minase.gltf).seek('Vowels',0)
  kanamori.vrm.humanoid.setNormalizedPose(stand)
  kanamori.vrm.update(0)
  kanamori.scene.updateMatrixWorld(true)
  kanamori.vrm.springBoneManager?.reset()
  for(let i=0;i<24;i++)kanamori.vrm.update(1/60)
  for(const [i,a] of [minase,vrm,kanamori].entries()){
    a.scene.visible=true
    a.scene.position.x=(i-1)*.738
  }
  view({w:2420,h:1900,span:1.9/unit,y:1234-.911/unit,bg:0xf8f6f0})
  return renderer.domElement.toDataURL().split(',')[1]
}
