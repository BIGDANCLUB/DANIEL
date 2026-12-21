import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { galmomPlayer } from './player.mjs'
import { wagonRig } from '../../wagon3d/rig.mjs'
import { HDRLoader } from 'three/examples/jsm/loaders/HDRLoader.js'
import { props } from './set.mjs'
import { illuminate } from '../v4/light.mjs'
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:true})
const scene=new T.Scene(),sun=new T.DirectionalLight(),sky=new T.HemisphereLight()
scene.add(sun,sun.target,sky)
const onSet=props(scene)
const px=1.6/1740
const urls={vrm:'./out/galmom_v1.vrm',glb:'./out/galmom_v1.glb',minase:'../out/minase_v4.vrm',kanamori:'../kanamori/out/kanamori_v2.vrm',van:'../../cars3d/out/van.glb',car:'../../wagon3d/out/galmom_wagon.glb'}
let driver,rig,environment
const loaded=new Map()
async function load(key){
 if(!loaded.has(key)){
    const loader=new GLTFLoader()
    if(urls[key].endsWith('vrm'))loader.register(p=>new VRMLoaderPlugin(p))
    const model=await loader.loadAsync(new URL(urls[key],import.meta.url).href)
    model.scene.traverse(o=>{if(o.isSkinnedMesh)o.frustumCulled=false})
    scene.add(model.scene)
    model.userData.vrm?.update(0)
    if(key==='vrm')driver=galmomPlayer(model)
    if(key==='car')rig=wagonRig(model.scene)
    loaded.set(key,model)
 }
 return loaded.get(key)
}
function stand(model,face={}){
 const vrm=model.userData.vrm
 if(vrm){
    vrm.humanoid.resetNormalizedPose()
    for(const s of [-1,1]){
      const side=s===1?'left':'right',bone=k=>vrm.humanoid.getNormalizedBoneNode(side+k)
      bone('UpperArm').rotation.z=-s*1.32
      bone('LowerArm').rotation.set(-.076,0,-s*.014)
      bone('Hand').rotation.set(-.36*s,-s*.048,-s*.04)
      for(const [n,d] of ['Index','Middle','Ring','Little'].entries()){
        for(const [k,a] of [['Proximal',.165],['Intermediate',.25],['Distal',.15]])
           bone(d+k).rotation.z=-s*(a+.024*n)
      }
    }
    vrm.expressionManager.resetValues()
    for(const [k,f]of Object.entries(face))vrm.expressionManager.setValue(k,f)
    vrm.update(0)
 }
 model.scene.updateMatrixWorld(true)
}
function camera(w,h,span,y,yaw,x=0,z=0,pitch=0){
 const a=span*px*.5,b=a*w/h
 const c=new T.OrthographicCamera(-b,b,a,-a,.01,20)
 const target=new T.Vector3(x,1830-y,z).multiplyScalar(px)
 const r=T.MathUtils.degToRad(yaw),p=T.MathUtils.degToRad(pitch)
 c.position.set(-Math.sin(r)*Math.cos(p),Math.sin(p),Math.cos(r)*Math.cos(p)).multiplyScalar(4).add(target)
 c.lookAt(target)
 return c
}
async function lighting(car,view){
 if(car&&!environment){
    environment=await new HDRLoader().loadAsync('/cars3d/.cache/light/studio_garden_2k.hdr')
    environment.mapping=T.EquirectangularReflectionMapping
 }
 scene.environment=car?environment:null
 scene.environmentIntensity=.72
 if(car && view){
   scene.background=environment
   scene.backgroundBlurriness=.09
   scene.backgroundIntensity=.805
 }
}
function perspective(w,h,eye,look,fov){
 const c=new T.PerspectiveCamera(fov,w/h,.012,70)
 c.position.fromArray(eye)
 c.lookAt(...look)
 return c
}
export async function draw({w=800,h=960,y=307,span=491,yaw=0,pitch=0,x=0,z=0,asset='vrm',face={},light='day',bg=0xffffff,png=true,clip,t=0,car=false,eye,look,fov=39,garden=true,debug=false,preview=true}={}){
 if(renderer.domElement.width!==w||renderer.domElement.height!==h)renderer.setSize(w,h)
 scene.background=new T.Color(bg)
 const model=await load(asset)
 if(car)await load('car')
 for(const [name,m] of loaded)m.scene.visible=name===asset||car&&name==='car'
 await lighting(car,garden)
 illuminate(sun,sky,light)
 if(clip){
    const control=driver.seek(clip,t,face)
    if(car){
      rig.door(control.door)
      rig.window(control.window)
      rig.steeringWheel(control.wheel)
    }
    if(debug){
      const names=['head','rightHand','leftHand','rightFoot','leftFoot','rightUpperArm','rightLowerArm','leftLowerArm','rightIndexDistal']
      console.log(JSON.stringify([clip,t,...names.map(n=>driver.vrm.humanoid.getNormalizedBoneNode(n).getWorldPosition(new T.Vector3()).toArray().map(a=>+a.toFixed(3)))]))
    }
 }else {
   stand(model,face)
   if(car){
     rig.window(0)
     rig.door(0)
     rig.steeringWheel(0)
   }
 }
 onSet(preview?model.userData.vrm:null,car&&asset!=='van',car&&clip==='Drive',rig,!garden)
 renderer.render(scene,eye?perspective(w,h,eye,look,fov):camera(w,h,span,y,yaw,x,z,pitch))
 return renderer.domElement.toDataURL(png?'image/png':'image/jpeg',.963)
}
export async function check(){
 const {replay}=await import('./replay.mjs')
 return replay(await load('vrm'),await load('glb'),(await load('car')).scene)
}
