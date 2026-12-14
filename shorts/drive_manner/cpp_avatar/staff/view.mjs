import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {VRMLoaderPlugin} from '@pixiv/three-vrm'
import {staffPlayer} from './player.mjs'

export const unit=1.72/1218
export const stage=new T.Scene()
export const camera=new T.OrthographicCamera(-1,1,1,-1,.001,12)
export const renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true})
export const actors={}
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
  actors[kind]={gltf,scene,mixer,clips,takes,vrm}
  return {clips:animations.map(c=>[c.name,c.duration]),takes:takes?Object.keys(takes.takes):[],bones:vrm&&Object.keys(vrm.humanoid.humanBones),expressions:vrm&&Object.keys(vrm.expressionManager.expressionMap)}
}
export function frame({kind='glb',take,time=0,exp={},showT=false}={}){
  const {scene,mixer,clips,takes,vrm}=actors[kind]
  for(const a of Object.values(actors))a.scene.visible=a.scene===scene
  if(takes){
    if(showT)takes.release()
    else takes.seek(take||'Stand',time)
    if(Object.keys(exp).length){
      for(const [k,v] of Object.entries(exp))vrm.expressionManager.setValue(k,v)
      vrm.expressionManager.update()
    }
  }else if(kind==='glb'){
    mixer.stopAllAction()
    scene.traverse(o=>{if(o.morphTargetInfluences)o.morphTargetInfluences.fill(0)})
    if(showT)scene.traverse(o=>{if(o.isBone)o.quaternion.identity()})
    if(take){
      const a=clips[take].reset().setLoop(T.LoopOnce,1)
      a.clampWhenFinished=true
      a.play()
      mixer.update(time)
    }
    scene.traverse(o=>{if(o.morphTargetDictionary)for(const [k,i] of Object.entries(o.morphTargetDictionary)){
        const value=exp[k]??(k.startsWith('blink')?exp.blink:null)
        if(value!=null)o.morphTargetInfluences[i]=value
    }})
  }
  scene.updateMatrixWorld(true)
}
export function view({w=720,h=800,span=206,x=0,y=108,z=0,a=0,pitch=0,bg=0xffffff}={}){
  const half=unit*span/2
  Object.assign(camera,{left:-half*w/h,right:half*w/h,top:half,bottom:-half})
  const look=new T.Vector3(x,1234-y,z).multiplyScalar(unit)
  camera.position.setFromSphericalCoords(4,(90-pitch)*Math.PI/180,a*Math.PI/180).add(look)
  camera.lookAt(look)
  camera.updateProjectionMatrix()
  if(renderer.domElement.width!==w||renderer.domElement.height!==h)renderer.setSize(w,h,false)
  stage.background=bg===null?null:bg.isTexture?bg:new T.Color(bg)
  renderer.render(stage,camera)
}
export function draw(opts){
  frame(opts)
  view(opts)
  return renderer.domElement.toDataURL().split(',')[1]
}
