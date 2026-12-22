import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { minasePlayer } from '../../v3/player.mjs'
import { referenceLight } from '../../v5/light.mjs'

const V=(...a)=>new T.Vector3(...a), S=1.68/1006, rad=Math.PI/180
const world=(x,y,z)=>V(x,1014.7375-y,z).multiplyScalar(S)
const renderer=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true})
const scene=new T.Scene(),sun=new T.DirectionalLight(),sky=new T.HemisphereLight()
scene.add(sun,sun.target,sky)
const pool={}
const files={r1:'out/minase_v6_r1.vrm',body:'v6/body/out/minase_v6_body.vrm',v5:'out/minase_v5_r3.vrm',v4:'out/minase_v4.vrm',v6:'v6/merge/out/minase_v6.vrm',glb:'v6/merge/out/minase_v6.glb'}
export async function open(key){
  if(pool[key])return pool[key].info
  const loader=new GLTFLoader()
  if(key!=='glb')loader.register(p=>new VRMLoaderPlugin(p))
  const asset=await loader.loadAsync('/cpp_avatar/'+(files[key]||key)),root=asset.scene,vrm=asset.userData.vrm
  // Let three-vrm apply the initial neutral gaze once, before the first
  // authored lookDown / lookRight track is evaluated by minasePlayer.
  vrm?.lookAt?.update(0)
  const actor=vrm?minasePlayer(asset):null
  const info={key,meshes:0,bones:vrm?Object.keys(vrm.humanoid.humanBones).length:0,takes:actor?Object.keys(actor.takes):asset.animations.map(x=>x.name),expressions:vrm?Object.keys(vrm.expressionManager.expressionMap):[]}
  root.traverse(o=>{
    if(!o.isMesh)return
    info.meshes++
    o.frustumCulled=false
    for(const m of [].concat(o.material))m.toneMapped=false
  })
  const mixer=actor?null:new T.AnimationMixer(root)
  pool[key]={asset,root,vrm,actor,info,mixer}
  root.visible=false;scene.add(root)
  return info
}
const wheel=new T.Mesh(new T.TorusGeometry(103*S,9.35*S,20,112),new T.MeshStandardMaterial({color:0x252635,roughness:.6}))
wheel.position.copy(world(0,259,248))
wheel.rotation.x=Math.atan(.358);scene.add(wheel)
function pose(key,o) {
  const {root,actor,vrm,mixer,asset}=pool[key]
  const {take='Vowels',time=0,face={smile:.86},hide=[],override={}}=o
  for(const k in pool)pool[k].root.visible=key===k
  root.position.set(0,0,0)
  if(actor){
    if(take)actor.seek(take,time)
    else actor.release()
    const em=vrm.expressionManager
    if(face)for(const [k,w]of Object.entries(face))if(em.getExpression(k))em.setValue(k,w)
    em.update()
  }else if(take){
    mixer.stopAllAction()
    const action=mixer.clipAction(T.AnimationClip.findByName(asset.animations,take)).setLoop(T.LoopOnce,1)
    action.clampWhenFinished=true;action.play();mixer.setTime(time)
  }
  root.traverse(x=>{
    if(x.isMesh){
      const n=parseInt(x.name)||parseInt(x.parent.name)
      x.visible=!hide.includes(n)&&(!o.noInk||!(/Contour|outline/i.test(x.material.name)))
    }
  })
  for(const [n,v]of Object.entries(override))root.getObjectByName(n).rotation.set(...v.map(a=>a*rad),'YXZ')
  if(['Drive','Itadakimasu'].includes(take))root.position.y=336*S
  wheel.visible=!!o.wheel
  phone.visible=!!o.phone
  if(o.phone)phonePose(root)
  chair.visible=!!o.lap
  if(o.lap)relaxOnLap(root,o.lap)
  if(o.replay){
    const em=vrm.expressionManager
    for(const [name,v] of o.replay.tracks){
      if(name==='@hips')root.getObjectByName('hips').position.fromArray(v)
      else if(name.startsWith('$'))em.setValue(name.slice(1),v[0])
      else root.getObjectByName(name).quaternion.fromArray(v)
    }
    em.update()
    if(o.replay.facial)root.traverse(mesh=>{
      if(!mesh.isSkinnedMesh||!mesh.morphTargetDictionary)return
      const tracks=o.replay.facial[parseInt(mesh.name)||parseInt(mesh.parent.name)]
      if(tracks)for(const [name,i]of Object.entries(mesh.morphTargetDictionary)){
        if(name in tracks)mesh.morphTargetInfluences[i]=tracks[name]
      }
    })
  }
  root.updateMatrixWorld(true)
  return root
}
// Orthographic studio sweep in camera space. Keep the comparison boards
// on plain paper, and add contact shadows for standing movie frames only.
const sweep=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
  depthTest:false,depthWrite:false,
  uniforms:{baseLine:{value:0},body:{value:0},bearing:{value:0}},
  vertexShader:"varying vec2 coord;void main(){coord=uv;gl_Position=vec4(position.xy,0.9999,1.);}",
  fragmentShader:`varying vec2 coord;
    uniform float baseLine,body,bearing;
    void main(){
      vec3 low=vec3(.862,.857,.888),high=vec3(.969,.960,.947);
      vec3 col=mix(low,high,smoothstep(-.08,.72,coord.y));
      col+=.034*exp(-dot(coord-.5,coord-.5)*5.);
      vec2 d=vec2(coord.x-.5,coord.y-baseLine);
      float halfGap=.052*cos(bearing);
      d.x+=.017*sin(bearing);
      col-=body*(.097*exp(-d.x*d.x*30.-d.y*d.y*1485.)+
        .117*exp(-pow(abs(abs(d.x)-abs(halfGap)),2.)*320.-d.y*d.y*11000.));
      gl_FragColor=vec4(col,1.);
    }`
}))
sweep.frustumCulled=false;sweep.renderOrder=-100;scene.add(sweep)
export function draw(key,o={}) {
  const {w=720,h=1040,x=0,y=511,z=0,span=1070,yaw=0,pitch=0,light='paper',bg=0xf6f5f3,roll=0}=o
  const root=pose(key,o)
  sweep.visible=!!o.stage
  sweep.material.uniforms.body.value=span>1000?1:0
  sweep.material.uniforms.baseLine.value=(y+.5*span-1014.74)/span
  sweep.material.uniforms.bearing.value=rad*yaw
  referenceLight(sun,sky,light,yaw)
  const height=S*span/2,width=height*w/h
  const cam=new T.OrthographicCamera(-width,width,height,-height,o.cut?1.45-o.cut*S:.005,20)
  const center=world(x,y,z)
  if(o.follow){
    const p=root.getObjectByName(o.follow).getWorldPosition(V())
    center.copy(p).add(V(...(o.offset||[0,0,0])).multiplyScalar(S))
  }
  const d=V(-Math.sin(rad*yaw)*Math.cos(rad*pitch),Math.sin(rad*pitch),Math.cos(rad*yaw)*Math.cos(rad*pitch))
  cam.position.copy(center).addScaledVector(d,1.45)
  cam.lookAt(center)
  cam.rotateZ(rad*roll)
  if(renderer.domElement.width!==w||renderer.domElement.height!==h)renderer.setSize(w,h,false)
  renderer.setClearColor(bg??0,bg===null?0:1)
  renderer.render(scene,cam)
  if(renderer.getContext().isContextLost())throw Error('Lost WebGL context')
  return renderer.domElement
}
export function still(key,o={}){return draw(key,o).toDataURL(o.png?'image/png':'image/jpeg',.965)}
export function check(key) {
  const {actor,root,info,asset,mixer}=pool[key]
  const frames={}
  if(!actor){
    for(const clip of asset.animations){
      mixer.stopAllAction()
      const action=mixer.clipAction(clip)
      action.setLoop(T.LoopOnce,1)
      action.clampWhenFinished=true
      action.reset().play()
      const end=Math.round(clip.duration*30)
      for(let i=0;i<=end;i++){
        mixer.setTime(i/30)
        root.updateMatrixWorld(true)
        root.traverse(o=>{
          if(!o.matrixWorld.elements.every(Number.isFinite)||o.morphTargetInfluences?.some(v=>!Number.isFinite(v)))throw Error(clip.name+' '+o.name)
        })
      }
      frames[clip.name]=end+1
    }
    draw(key,{w:400,h:680,take:'Drive'})
    return {...info,frames,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles}
  }
  for(const [take,d] of Object.entries(actor.takes)){
    for(let i=0;i<=d.frames;i++){
      actor.seek(take,i/actor.fps)
      root.traverse(o=>{
        if(!o.matrixWorld.elements.every(Number.isFinite)||o.morphTargetInfluences?.some(v=>!Number.isFinite(v)))throw Error(take+' '+o.name)
      })
    }
    frames[take]=d.frames+1
  }
  draw(key,{w:400,h:680})
  return {...info,frames,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles}
}
import {reach} from '/dm006/film/props.mjs'
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
const phone=new T.Group()
scene.add(phone)
phone.position.copy(world(70,204,174))
phone.rotation.set(-.1,-2.92,-.02,'YXZ')
const chassis=new T.Mesh(new RoundedBoxGeometry(.079,.158,.013,5,.0055),new T.MeshStandardMaterial({color:0x31333f,roughness:.55}))
phone.add(chassis)
for(const y of [.060,.042]){
 const lens=new T.Mesh(new T.CylinderGeometry(.007,.007,.003,24),new T.MeshStandardMaterial({color:0x161720}))
 lens.rotation.x=Math.PI/2;lens.position.set(.025,y,-.0073)
 phone.add(lens)
}
function phonePose(root){
  for (const digit of ["Metacarpal","Proximal","Distal"])root.getObjectByName("leftThumb"+digit).rotation.set(0,0,0)
  const local=(x,y,z)=>V(x,y,z).applyQuaternion(phone.quaternion)
  reach(root,scene,'left',local(-.054,-.046,-.022).add(phone.position).toArray(),[.72,-1,-.37],local(1,.22,-.032).toArray(),local(-.25,1,.19).toArray(),.68)
  root.updateMatrixWorld(true)
}
export async function sheet(name,key,opts={}){
  const s=await import('./sheets.mjs')
  await open(name==='r1_r2'?'r1':'v5');await open(key)
  if(name in s)return s[name](draw,key,opts)
  const gallery=await import('../merge/gallery.mjs')
  return gallery[name](draw,key,opts)
}
// Contact diagnostics use the actual skinned vertices after the film's
// reach() override, in the coordinate system of the handset, in mm.
export function gripScan(key){
  const root=pose(key,{take:'Drive',face:{wheelGrip:0},phone:true})
  phone.updateMatrixWorld(true)
  const inv=phone.matrixWorld.clone().invert(),pt=V()
  const wrist=root.getObjectByName('leftHand').getWorldPosition(V()).applyMatrix4(inv).multiplyScalar(1000).toArray()
  let joint,stats={}
  root.traverse(mesh=>{
    if(!mesh.isSkinnedMesh||parseInt(mesh.name)!==8&&parseInt(mesh.parent.name)!==8||/Contour/.test(mesh.material.name))return
    const attr=mesh.geometry.attributes
    const transform=inv.clone().multiply(mesh.matrixWorld)
    for(let i=0;i<attr.position.count;i++){
      if(attr.position.getX(i)<.535)continue
      mesh.getVertexPosition(i,pt).applyMatrix4(transform).multiplyScalar(1000)
      let peak=-1
      for(let k=0;k<4;k++){
        const weight=attr.skinWeight.getComponent(i,k)
        if(weight>peak){peak=weight;joint=mesh.skeleton.bones[attr.skinIndex.getComponent(i,k)].name}
      }
      const q=stats[joint]??={count:0,min:[1e4,1e4,1e4],max:[-1e4,-1e4,-1e4],inside:0,depth:0}
      q.count++
      pt.toArray().forEach((v,j)=>{q.min[j]=Math.min(q.min[j],v);q.max[j]=Math.max(q.max[j],v)})
      let depth=Math.min(39.5-Math.abs(pt.x),79-Math.abs(pt.y),6.5-Math.abs(pt.z))
      if(depth>0)q.inside++
      if(depth>q.depth){
        q.depth=depth
        q.hit=pt.toArray()
        q.source=[attr.position.getX(i)/S-334.02,788.7375-attr.position.getY(i)/S,attr.position.getZ(i)/S+10]
      }
    }
  })
  return {wrist,stats}
}
import {belt} from '/cars3d/pose.js'
import {phoneCheck,wheelCheck,belts} from './contacts.mjs'
export function fit(key){
  const root=pose(key,{take:'Drive',face:{wheelGrip:0},phone:true})
  const phoneBox=phoneCheck(root,phone)
  pose(key,{take:'Drive',wheel:true})
  const wheelFit=wheelCheck(root,wheel)
  const group=belt({driver_hip:root.getObjectByName('hips').getWorldPosition(V()).toArray()},false)
  const webbing=belts(root,group,true)
  return {phoneBox,wheelFit,webbing}
}
// A proof pose may include prop IK (e.g. the DM-006 handset). Record the raw
// joint transforms so the same intersection test can be run on those poses.
export function record(key,options) {
  const root=pose(key,options)
  let bones
  root.traverse(o=>{if(o.isSkinnedMesh&&!bones)bones=o.skeleton.bones})
  const tracks=[['@hips',bones[0].position.toArray()]]
  bones.forEach(b=>tracks.push([b.name,b.quaternion.toArray()]))
  for(const n of ['seatDrape','wheelGrip','spoonHold'])tracks.push(['$'+n,[pool[key].vrm.expressionManager.getValue(n)||0]])
  return {tracks,...(options.lap?{relaxedHands:true}:{})}
}

// An extra, static comparison with seated.png. It uses the café pose for
// hip, knee and ankle, with hands at rest and no cutlery in the fingers.
// The chair is a studio prop. Neither it nor this pose is embedded in VRM.
function makeChair(){
  const group=new T.Group()
  function timber(width,height,depth,x,y,z,rotX=0,rotZ=0,radius=2.8,color=0xdca06e){
    const mat=new T.MeshStandardMaterial({color,roughness:.54,emissive:color,emissiveIntensity:.43})
    const block=new T.Mesh(new RoundedBoxGeometry(width*S,height*S,depth*S,4,radius*S),mat)
    block.position.copy(world(x,y,z));block.rotation.set(rotX,0,rotZ);group.add(block)
    return block
  }
  timber(237,17.5,210,0,495.3,-7,0,0,6.6,0xefbb8a)
  timber(207,23,13,0,509,80,0,0,2.1,0xd19b6e)
  for(const s of [1,-1]){
    timber(13,19,183,s*96,510,-6,0,0,1.8,0xd09b6e)
    timber(17,247,17,s*105,624,78,-.045,.074*s)
    timber(17,247,17,s*105,624,-92,.068,.074*s)
    timber(16,166,17,s*97,422,-102,-.14,0,3.8)
    timber(10,10,183,s*105,611,-7,0,0,3.2,0xd49b68)
  }
  timber(226,89,21,0,343,-117,-.14,0,7.25,0xe7b181)
  timber(208,11,11,0,609,-92,0,0,3.3,0xd7a071)
  group.visible=false
  scene.add(group);return group
}
const chair=makeChair()
function relaxOnLap(root,opt){
  const {x=56,y=379,z=163,dip=-.141,angle=.394,roll=.34,bend=.08,spread=.491,share=2.68}=opt
  root.traverse(m=>{
    if(m.isSkinnedMesh&&(parseInt(m.name)===8||parseInt(m.parent.name)===8))m.morphTargetInfluences?.fill(0)
  })
  for(const [s,side] of [[1,'left'],[-1,'right']]){
    const node=suffix=>root.getObjectByName(side+suffix)
    for(const part of ['Metacarpal','Proximal','Distal'])node('Thumb'+part).rotation.set(0,0,0)
    reach(root,scene,side,world(s*x,y,z).toArray(),[s*spread,-1,-.32],[-s*angle,dip,1],[-s,roll,-angle],bend)
    // Hand attitude is fixed in the frame of the lap. Move excess twist
    // from the deltoid to the forearm without moving wrist or elbow.
    const upper=node('UpperArm').quaternion,low=node('LowerArm').quaternion
    const turn=new T.Quaternion().setFromAxisAngle(V(1,0,0),2*share*Math.atan2(upper.x,upper.w))
    low.premultiply(turn);upper.multiply(turn.invert())
    node('ThumbMetacarpal').rotation.set(-.16,s*.16,.005*s)
    node('ThumbProximal').rotation.set(0,.042*s,-.086*s)
    for(const [j,k] of ['Index','Middle','Ring','Little'].entries())
      node(k+'Proximal').rotation.set(0,s*(j-1.5)*.011,-s*(bend*.7+[.202,.061,.008,.031][j]))
  }
}
export function extents(key,opts){
  const root=pose(key,opts),p=V(),report={}
  root.traverse(m=>{
    if(!m.isSkinnedMesh||!m.visible)return
    const id=parseInt(m.name)||parseInt(m.parent.name)
    if(![8,16,18,19].includes(id)||/Contour/.test(m.material.name))return
    const a=m.geometry.attributes.position
    const boxes=report[id]??={}
    for(let i=0;i<a.count;i++){
      m.getVertexPosition(i,p).applyMatrix4(m.matrixWorld).divideScalar(S)
      const x=p.x,y=1014.7375-p.y,z=p.z
      if(id===8&&Math.abs(a.getX(i))<.558)continue
      const k=id===8?Math.floor(z/20)*20:(id===16?Math.floor(z/50)*50:0)
      const box=boxes[k]??=[Infinity,-Infinity,Infinity,-Infinity,Infinity,-Infinity]
      for(const [n,t]of [x,y,z].entries()){
        box[2*n]=Math.min(box[2*n],+t.toFixed(2));box[2*n+1]=Math.max(box[2*n+1],+t.toFixed(2))
      }
    }
  })
  return report
}
// Project each hand vertex onto the actual skirt triangles, vertically
// over the lap and laterally on either side of the standing figure.
export function restingGaps(key,options,side=0) {
  const support=p=>side?V(p.y,p.x*side,p.z):p
  const root=pose(key,options),bins=new Map(),stats={}
  root.traverse(m=>{
    if(!m.isSkinnedMesh||!m.visible||(parseInt(m.name)||parseInt(m.parent.name))!==16)return
    const ids=m.geometry.index.array,coords=[]
    for(let i=0;i<m.geometry.attributes.position.count;i++){
      const p=m.getVertexPosition(i,V()).applyMatrix4(m.matrixWorld).divideScalar(S)
      coords.push(support(p))
    }
    for(let i=0;i<ids.length;i+=3){
      const p=coords[ids[i]],q=coords[ids[i+1]],r=coords[ids[i+2]]
      if(Math.max(p.y,q.y,r.y)<(side?24:560))continue
      const ax=q.x-p.x,az=q.z-p.z,bx=r.x-p.x,bz=r.z-p.z,d=ax*bz-az*bx
      if(Math.abs(d)<.000001)continue
      for(let x=Math.floor(Math.min(p.x,q.x,r.x)/10);x<=Math.floor(Math.max(p.x,q.x,r.x)/10);x++)
        for(let z=Math.floor(Math.min(p.z,q.z,r.z)/10);z<=Math.floor(Math.max(p.z,q.z,r.z)/10);z++){
          const k=x*1000+z
          if(!bins.has(k))bins.set(k,[])
          bins.get(k).push({p,q,r,ax,az,bx,bz,d})
        }
    }
  })
  root.traverse(m=>{
    if(!m.isSkinnedMesh||!m.visible||(parseInt(m.name)||parseInt(m.parent.name))!==8||/Contour/.test(m.material.name))return
    const a=m.geometry.attributes
    for(let i=0;i<a.position.count;i++){
      const bindX=a.position.getX(i)
      if(side?side*bindX<.411:Math.abs(bindX)<.502)continue
      const pos=m.getVertexPosition(i,V()).applyMatrix4(m.matrixWorld).divideScalar(S)
      const p=support(pos)
      const key=Math.floor(p.x/10)*1000+Math.floor(p.z/10)
      let gap=Infinity
      for(const f of bins.get(key)||[]){
        const x=p.x-f.p.x,z=p.z-f.p.z,u=(x*f.bz-z*f.bx)/f.d,v=(z*f.ax-x*f.az)/f.d
        if(u<0||v<0||u+v>1)continue
        gap=Math.min(gap,p.y-f.p.y-(f.q.y-f.p.y)*u-(f.r.y-f.p.y)*v)
      }
      if(!isFinite(gap))continue
      let j=0
      for(let n=1;n<4;n++)if(a.skinWeight.getComponent(i,n)>a.skinWeight.getComponent(i,j))j=n
      const bone=m.skeleton.bones[a.skinIndex.getComponent(i,j)].name.replace(/Proximal|Intermediate|Distal|Metacarpal/,'')
      const mm=+(gap*S*1000).toFixed(2)
      if(!stats[bone]||stats[bone][0]>mm)stats[bone]=[mm,...[pos.x,1014.7375-pos.y,pos.z].map(t=>+t.toFixed(1))]
    }
  })
  return stats
}

// Orthographic spans in the standing pose. Exclude contour shells and
// earrings so that thickness and ornament swing do not affect the ratio.
export function proportions(key){
  const root=pose(key,{take:'Vowels',time:0,face:null}),p=V()
  const spans={}
  function measure(k,v){
    const a=spans[k]??=[1e9,-1e9]
    a[0]=Math.min(a[0],v);a[1]=Math.max(a[1],v)
  }
  root.traverse(m=>{
    if(!m.isSkinnedMesh||!m.visible||/Contour|outline/i.test(m.material.name))return
    const part=parseInt(m.name)||parseInt(m.parent.name)
    if(![1,4,5,6,7,8,14,16,17,18,19].includes(part))return
    const pos=m.geometry.attributes.position
    for(let i=0;i<pos.count;i++){
      m.getVertexPosition(i,p).applyMatrix4(m.matrixWorld).multiplyScalar(1000)
      let {x,y,z}=p
      measure('height',y)
      if(part===1){
        measure('head',y)
        if(y>1482&&y<1540)measure('face',x)
      }
      if([4,5,6,7].includes(part)&&y>=1480){
        measure('head',y)
        if(y>1494&&y<1536)measure('hairAtEyes',x)
      }
      if(part===8&&y>=1279&&y<1362)measure('shoulders',x)
      if(part===14)measure('belt',x)
      if(part===16&&Math.abs(y-924)<9)measure('hipsDressed',x)
      if(part===17&&x>0&&y<406&&y>295)measure('calf',x)
      if(part===19)measure('bootLength',z)
    }
  })
  const mm=Object.fromEntries(Object.entries(spans).map(([k,[a,b]])=>[k,+(b-a).toFixed(2)]))
  const f=v=>+v.toFixed(4)
  return {mm,heads:f(mm.height/mm.head),shoulderToFace:f(mm.shoulders/mm.face),
    shoulderToHead:f(mm.shoulders/mm.hairAtEyes),shoulderToHeight:f(mm.shoulders/mm.height),
    beltToShoulder:f(mm.belt/mm.shoulders),hipToShoulder:f(mm.hipsDressed/mm.shoulders)}
}
export function webbingMesh(){
  const b=belt({driver_hip:[0,0,0]},false)
  return b.children.slice(0,6).map(o=>{
    o.updateMatrix()
    const p=[],q=V(),a=o.geometry.attributes.position
    for(let i=0;i<a.count;i++){
      q.fromBufferAttribute(a,i).applyMatrix4(o.matrix).divideScalar(S)
      p.push(q.x,438-q.y,4+q.z)
    }
    return {p,idx:Array.from(o.geometry.index.array)}
  })
}
// Reproduce a saved film pose relative to the driver's hip. For rapid
// iteration also retain the rest locations of any offending triangles.
export function webbingReplay(key,replay,detail=false) {
  const root=pose(key,{take:'Drive',face:null,replay})
  const group=belt({driver_hip:root.getObjectByName('hips').getWorldPosition(V()).toArray()},false)
  const result=belts(root,group,true,detail)
  for(const o of group.children){o.geometry.dispose();o.material.dispose()}
  return result
}

// Compare the decoded clips in both loaders. Checking the actual skeleton
// excludes the extra normalized control nodes created by the VRM plugin.
export function playback(){
  function parts(key){
    let bones
    const morphs=new Map()
    pool[key].root.traverse(o=>{
      if(!o.isSkinnedMesh)return
      bones??=o.skeleton.bones
      if(o.morphTargetInfluences?.length){
        const name=o.name
        if(morphs.has(name))throw Error('Ambiguous morph mesh '+name)
        morphs.set(name,o.morphTargetInfluences)
      }
    })
    return {bones,morphs}
  }
  const vrm=parts('v6'),glb=parts('glb'),{actor}=pool.v6
  const pairs=vrm.bones.map((o,i)=>{
    if(glb.bones[i].name!==o.name)throw Error(o.name+' bone order')
    return [o,glb.bones[i]]
  })
  const morphs=[...vrm.morphs].map(([name,a])=>{
    const b=glb.morphs.get(name)
    if(b?.length!==a.length)throw Error('Morph count '+name)
    return [name,a,b]
  })
  const clips={},report={bones:pairs.length,meshes:morphs.length,frames:0,clips}
  for(const [take,d] of Object.entries(actor.takes)){
    const row=clips[take]={frames:d.frames+1,positionMm:0,rotationElement:0,targetWeight:0}
    for(let i=0;i<row.frames;i++){
      const opts={take,time:i/actor.fps,face:null}
      pose('v6',opts);pose('glb',opts);report.frames++
      for(const [a,b] of pairs){
        const v=a.matrixWorld.elements,g=b.matrixWorld.elements
        const mm=1000*Math.hypot(v[12]-g[12],v[13]-g[13],v[14]-g[14])
        if(row.positionMm<mm){row.positionMm=mm;row.farthest=[a.name,i]}
        for(let j=0;j<12;j++)row.rotationElement=Math.max(row.rotationElement,Math.abs(v[j]-g[j]))
      }
      for(const [name,a,b] of morphs)for(let j=0;j<a.length;j++){
        const w=Math.abs(a[j]-b[j])
        if(row.targetWeight<w){row.targetWeight=w;row.target=[name,j,i]}
      }
    }
  }
  return report
}

// Compare the same pose with and without the recessed jaw sections. This
// measures the visible result after depth testing, before JPEG compression.
export function jawSweep(key,changes,tests){
  const root=pool[key].root,parts=[]
  root.traverse(o=>{
    if(!o.isSkinnedMesh||(parseInt(o.name)||parseInt(o.parent.name))!==1)return
    const name=o.material.name,limit=changes[name]?.originalIndices
    if(limit&&o.geometry.index.count>limit)parts.push([o.geometry,limit,o.geometry.drawRange.count])
  })
  if(parts.length<2)throw Error('Expected skin and ink on the jaw')
  const gl=renderer.getContext(),stats=[]
  function pixels(spec,on){
    for(const [g,n,count] of parts)g.setDrawRange(0,on?count:n)
    const view=draw(key,spec),w=view.width,h=view.height
    const buf=new Uint8Array(4*w*h)
    gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,buf)
    return buf
  }
  try{
    for(const [name,spec] of Object.entries(tests)){
      const a=pixels(spec,false),b=pixels(spec,true)
      let diff=0,peak=0,rect=[spec.w,spec.h,0,0]
      for(let i=0;i<a.length;i+=4){
        const error=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]))
        if(error===0)continue
        peak=Math.max(peak,error)
        const x=(i/4)%spec.w,y=spec.h-1-Math.floor(i/4/spec.w)
        rect=[Math.min(rect[0],x),Math.min(rect[1],y),Math.max(rect[2],x),Math.max(rect[3],y)]
        diff++
      }
      stats.push({name,diff,peak,...(diff?{rect}:{})})
    }
  }finally{for(const [g,,count] of parts)g.setDrawRange(0,count)}
  return stats
}
