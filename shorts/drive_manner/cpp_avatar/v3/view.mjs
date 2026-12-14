import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {VRMLoaderPlugin} from '@pixiv/three-vrm'
import {minasePlayer} from './player.mjs'
import {plate} from './background.mjs'
import {makeStage} from './stage.mjs'
const unit=1.68/1006,rad=Math.PI/180
let actor,model,player,mixer,action,stage,kind,asset,source,current
const renderer=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true})
const scene=new T.Scene()
const vec=(...a)=>new T.Vector3(...a)
const origin=(x,y,z)=>vec(x,1014.7375-y,z).multiplyScalar(unit)
export async function open(name,bytes=null){
  if(actor){
    scene.remove(actor)
    mixer?.stopAllAction()
    actor.traverse(o=>{
      if(!o.isMesh)return
      o.geometry.dispose()
      o.skeleton?.dispose()
      for(const m of [].concat(o.material)){m.map?.dispose();m.dispose()}
    })
  }
  const loader=new GLTFLoader()
  if(name.startsWith('vrm'))loader.register(parser=>new VRMLoaderPlugin(parser))
  asset=bytes?await loader.parseAsync(bytes,''):await loader.loadAsync('/asset/'+name)
  actor=asset.scene;model=asset.userData.vrm;source=name
  scene.add(actor);actor.updateMatrixWorld(true)
  actor.traverse(o=>{if(o.isSkinnedMesh)o.frustumCulled=false})
  player=name==='vrm2'?await v2Player(model):model?minasePlayer(asset):null
  mixer=new T.AnimationMixer(actor);action=null;current=null
  const info={asset:name,clips:asset.animations.map(t=>[t.name,t.duration]),meshes:asset.parser.json.meshes.length}
  if(model)Object.assign(info,{version:model.meta.metaVersion,humanoid:Object.keys(model.humanoid.humanBones).length,expressions:Object.keys(model.expressionManager.expressionMap),springJoints:model.springBoneManager.joints.size,takes:Object.keys(player.takes)})
  return info
}
function morph(values){
  if(model){
    model.expressionManager.resetValues()
    for(const [k,v] of Object.entries(values))model.expressionManager.setValue(k,v)
    model.expressionManager.update()
  }else actor.traverse(o=>{
    if(o.morphTargetDictionary)for(const [key,i] of Object.entries(o.morphTargetDictionary))o.morphTargetInfluences[i]=values[key]??0
  })
}
export function pose({take,time=0,values,show='studio',follow=false}){
  actor.position.set(0,0,0)
  if(kind!==show){
    if(stage){
      scene.remove(stage)
      stage.traverse(o=>{o.geometry?.dispose();o.material?.dispose()})
    }
    stage=makeStage(show);kind=show;scene.add(stage)
  }
  if(model){
    if(take)player.seek(take,time)
    else player.release()
  }else if(source==='v3'){
    if(take!==current){
      mixer.stopAllAction();action=null
      if(take){
        const clip=T.AnimationClip.findByName(asset.animations,take)
        if(!clip)throw Error(take+' is not in the GLB')
        action=mixer.clipAction(clip);action.setLoop(T.LoopOnce,1);action.clampWhenFinished=true;action.play()
      }
      current=take
    }
    if(action){
      action.paused=false
      mixer.setTime(time)
    }else morph({})
  }
  if(values)morph(values)
  stage.userData.update?.(time)
  if(take==='Drive'||take==='Itadakimasu')actor.position.y=336*unit
  if(take==='WalkToCafe'&&follow)actor.position.z=-time*304/1.2*unit
  scene.updateMatrixWorld(true)
}
export function draw(opts={}){
  const {a=0,h=940,w=800,span=640,x=0,y=311,z=50,pitch=0,bg=0xf8fafc,distance=0}=opts
  pose(opts)
  actor.traverse(o=>{
    if(!o.isSkinnedMesh)return
    const idx=asset.parser.associations.get(o)?.meshes
    const cloth=idx!==undefined&&parseInt(asset.parser.json.meshes[idx]?.name)===16
    o.visible=!(opts.hideCloth&&cloth)
  })
  const d=distance?distance*unit:4
  const direction=vec(-Math.sin(a*rad)*Math.cos(pitch*rad), Math.sin(pitch*rad),Math.cos(a*rad)*Math.cos(pitch*rad))
  const size=span*unit*.5,ar=w/h
  const cam=distance?new T.PerspectiveCamera(2*Math.atan(size/d)/rad,ar,.015,15)
    :new T.OrthographicCamera(-size*ar,size*ar,size,-size,.015,15)
  const focus=origin(x,y,z)
  cam.position.copy(focus).addScaledVector(direction,d);cam.lookAt(focus)
  scene.background=plate(kind,ar)
  renderer.setSize(w,h,false)
  renderer.setClearColor(bg,opts.transparent?0:1)
  renderer.render(scene,cam)
  if(opts.canvas)return renderer.domElement
  return renderer.domElement.toDataURL('image/png').split(',')[1]
}
export function meta(){
  return player?Object.entries(player.takes).map(([n,t])=>[n,t.frames]):asset.animations.map(t=>[t.name,Math.round(t.duration*30)])
}
export async function collisions(take,times,verbose=false){
  const {contactTester}=await import('./contact.mjs')
  const show=take==='Drive'?'drive':take==='Itadakimasu'?'cafe':'studio'
  pose({take,time:0,show})
  const measure=contactTester(asset,stage)
  const report={}
  for(const t of times){
    pose({take,time:t,show})
    const hits=measure(verbose)
    if(Object.keys(hits).length)report[t.toFixed(3)]=hits
  }
  return report
}
// Give the old avatar the same human joint rotations without touching
// either of its files. Let its own springs settle and use only its presets.
async function v2Player(vrm){
  const ref=await new GLTFLoader().loadAsync('/asset/v3')
  const m=new T.AnimationMixer(ref.scene)
  function seek(key,t){
    m.stopAllAction()
    const clip=T.AnimationClip.findByName(ref.animations,key)
    m.clipAction(clip).play()
    m.setTime(t)
    const human=vrm.humanoid, exp=vrm.expressionManager
    human.resetNormalizedPose()
    exp.resetValues()
    for(const name of Object.keys(human.humanBones)){
      const a=ref.scene.getObjectByName(name),b=human.getNormalizedBoneNode(name)
      b.quaternion.copy(a.quaternion)
      if(name==='hips')b.position.copy(a.position)
    }
    const translate={notice:'angry',delight:'happy',smilingEyes:'blink'}
    ref.scene.traverse(o=>{
      if(!o.morphTargetDictionary)return
      for(const [from,i] of Object.entries(o.morphTargetDictionary)){
        const k=translate[from]||from
        if(exp.expressionMap[k])exp.setValue(k,Math.max(exp.getValue(k)||0,o.morphTargetInfluences[i]))
      }
    })
    vrm.update(0);vrm.scene.updateMatrixWorld(true)
    vrm.springBoneManager.reset()
    for(let i=0;i<90;i++)vrm.update(1/60)
  }
  return {takes:{},seek,release(){vrm.humanoid.resetNormalizedPose();vrm.expressionManager.resetValues();vrm.update(0);vrm.springBoneManager.reset()}}
}
// Exercise ordinary live VRM secondary motion after releasing a keyed take.
export function springs(){
  if(source!=='vrm')throw Error('VRM required')
  player.seek('Drive',1)
  player.release()
  actor.position.set(0,0,0)
  const bones=Array.from(model.springBoneManager.joints,j=>j.bone)
  const set=name=>model.humanoid.getNormalizedBoneNode(name)
  const maxDegrees={}
  let initial=[]
  for(let i=0;i<=165;i++){
    const phase=Math.max(0,(i-45)/120)*2*Math.PI,s=Math.sin(phase)
    set('head').rotation.y=-s*.39
    set('upperChest').rotation.y=-s*.191
    set('leftUpperLeg').rotation.x=.19*s
    set('rightUpperLeg').rotation.x=-.19*s
    model.update(1/60)
    actor.updateMatrixWorld(true)
    if(i===45)initial=bones.map(o=>o.quaternion.clone())
    if(i>=45)bones.forEach((o,k)=>{
      const angle=initial[k].angleTo(o.quaternion)/rad
      if(!Number.isFinite(angle))throw Error(o.name+' spring rotation')
      maxDegrees[o.name]=Math.max(maxDegrees[o.name]??0,angle)
    })
  }
  player.release()
  const peaks=['Hair','Pendant','Skirt'].map(k=>Math.max(...Object.keys(maxDegrees).filter(n=>n.includes(k)).map(n=>maxDegrees[n])))
  if(!peaks.every(d=>d>.01))throw Error(JSON.stringify(maxDegrees))
  return {samples:166,springJoints:bones.length,maxDegrees}
}
