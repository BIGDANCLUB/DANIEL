import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {VRMLoaderPlugin} from '@pixiv/three-vrm'
import {belt} from '../cars3d/pose.js'
import {finish} from '../highway3d/studio.mjs'
import {fade,driverIds} from './motion.mjs'

export const files={
  van:'../cpp_avatar/kanamori/out/kanamori_v2.vrm',
  kei:'../cpp_avatar/out/minase_v6.vrm',
  ...Object.fromEntries(driverIds.map(id=>[id,'../cpp_avatar/mobs/out/'+id+'_v1.vrm']))
}
const url=s=>new URL(s,import.meta.url).href
const V=(...args)=>new T.Vector3(...args)
const q=(x,y,z)=>new T.Quaternion().setFromEuler(new T.Euler(x,y,z))
const wave=(t,a,b,d=.25)=>fade(t,a,a+d)-fade(t,b,b+d)

function kanamori(bone,poses){
  for(const [k,b] of Object.entries(poses.drive.bones))bone(k).quaternion.fromArray(b.rotation)
  for(const s of [-1,1]){
    const b=k=>bone((s<0?'right':'left')+k)
    b('UpperLeg').rotation.set(-1.856,0,.033*s)
    const calf=q(-.695,0,.025*s)
    b('LowerLeg').quaternion.copy(b('UpperLeg').quaternion).invert().multiply(calf)
    b('Foot').quaternion.copy(calf).invert().multiply(q(-.14,.049*s,0))
  }
}

function minase(bone,data){
  const values={}
  for(const [k,a] of data.extras.minasePerformance.takes.Drive.tracks){
    if(k[0]==='$')values[k.slice(1)]=a[a.length===1?0:36]
    else if(k==='@hips')bone('hips').position.fromArray(a)
    else bone(k).quaternion.fromArray(a,a.length===4?0:144)
  }
  return values
}

// A configurable overlay on the actual left cuff. The source bracelet and
// its moving parent (leftLowerArm) stay intact. The old hands are under it.
async function wrist(bone){
  const face=finish((await new GLTFLoader().loadAsync(url('./out/gold_watch.glb'))).scene)
  const unit=1.80/1224, tilt=.638
  const n=V(0,Math.cos(tilt),Math.sin(tilt))
  face.name='WorkingDial'
  face.position.set((461.75-306)*unit,0,0).addScaledVector(n,(23.46+9.06)*unit)
  face.rotation.x=tilt-Math.PI/2
  bone('leftLowerArm').add(face)
  const hands=['Hour','Minute','Second'].map(name=>face.getObjectByName(name))
  function setTime(seconds){
    for (const [i,period] of [43200,3600,60].entries())
      hands[i].rotation.z=-(seconds%period)*Math.PI*2/period
  }
  return {face,hands,setTime}
}

// Place an unposed, T-pose humanoid. The two fixed hand targets are on the
// wheel's upper side arcs. The seated rig never reaches through the window.
function drivingMob(actor,bone,spec){
  const hip=V(...spec.driver_hip)
  const w=V(...spec.steering_center)
  const relHeight=bone('head').getWorldPosition(V()).y-bone('hips').getWorldPosition(V()).y
  const scale=.578/relHeight
  actor.scale.setScalar(scale)
  actor.position.copy(hip).sub(bone('hips').position.clone().multiplyScalar(scale))
  for(const s of [-1,1]){
    const b=k=>bone((s<0?'right':'left')+k)
    b('UpperLeg').rotation.set(-1.653,0,s*.047)
    const leg=q(-.83,0,.038*s)
    b('LowerLeg').quaternion.copy(b('UpperLeg').quaternion).invert().multiply(leg)
    b('Foot').quaternion.copy(leg).invert().multiply(q(-.148,0,0))
    const arm=b('UpperArm'),fore=b('LowerArm'),hand=b('Hand')
    const origin=arm.getWorldPosition(V()),goal=w.clone().add(V(.188*s,.058,-.082))
    const dir=goal.clone().sub(origin)
    const l1=fore.position.length()*scale,l2=hand.position.length()*scale
    const d=Math.min(dir.length(),l1+l2-.0001)
    const a=(l1*l1-l2*l2+d*d)/(2*d)
    dir.normalize()
    const hinge=V(.43*s,-1,0)
    hinge.addScaledVector(dir,-hinge.dot(dir)).normalize()
    const elbow=origin.clone().addScaledVector(dir,a).addScaledVector(hinge,Math.sqrt(Math.max(0,l1*l1-a*a)))
    const ax=V(s,0,0)
    const foreWorld=new T.Quaternion().setFromUnitVectors(ax,goal.clone().sub(elbow).normalize())
    arm.quaternion.setFromUnitVectors(ax,elbow.clone().sub(origin).normalize())
    fore.quaternion.copy(arm.quaternion).invert().multiply(foreWorld)
    hand.quaternion.copy(foreWorld).invert().multiply(q(0,-s*1.78,-s*.05))
    for(const digit of ['Index','Middle','Ring','Little']){
      for(const joint of ['Proximal','Intermediate','Distal']){
        const j=b(digit+joint)
        if(j)j.rotation.z=-s*(joint==='Proximal'?.59:.93)
      }
    }
  }
}

function mobBelt(spec){
  const [x,y,z]=spec.driver_hip
  const group=new T.Group()
  const dark=new T.MeshStandardMaterial({color:0x25272d,roughness:.79,side:T.DoubleSide})
  for(const pts of [[[-.256,.59,-.19],[-.185,.498,-.047],[-.149,.459,.063],[-.114,.427,.116],
    [-.035,.351,.146],[.042,.246,.157],[.133,.135,.136],[.213,.037,.072],[.245,-.018,.018]],
    [[-.243,-.04,-.013],[-.195,.051,.112],[0,.084,.165],[.197,.058,.093],[.245,-.018,.018]]]){
    const path=new T.CatmullRomCurve3(pts.map(v=>V(...v)))
    const positions=[],indices=[]
    for(let i=0;i<=36;i++){
      const across=V(0,.15,1).cross(path.getTangent(i/36)).normalize(),c=path.getPoint(i/36)
      for(const s of [-1,1])positions.push(...c.clone().addScaledVector(across,s*.021).toArray())
      const j=i*2
      if(i)indices.push(j-2,j-1,j,j,j-1,j+1)
    }
    const g=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(positions,3))
    g.setIndex(indices);g.computeVertexNormals()
    group.add(new T.Mesh(g,dark))
  }
  group.position.set(x,y,z)
  return group
}

function expression(id,t){
  if(id==='van'){
    const left=wave(t,13.42,14.27,.33)+.51*wave(t,19.28,19.75,.25)
    const panic=wave(t,28.51,36.21,.21)+wave(t,40.07,46.52,.3)
    return {yaw:.535*left,pitch:-.026*panic,
      face:{happy:.53*wave(t,1,5.6)+.73*wave(t,13,15),angry:.82*wave(t,18.55,25.67),lookLeft:.72*left,
        lookUp:.42*wave(t,28.5,28.9,.11),surprised:.9*panic,sad:.81*fade(t,84,88)}}
  }
  if(id==='kei'){
    const right=wave(t,5.92,6.46,.25)+.37*wave(t,30,31.17,.3)
    return {yaw:-.446*right,pitch:0,face:{lookRight:.65*right,notice:.49*right,
      worried:.74*wave(t,28,32),closedSmile:.87*fade(t,71,73),press:1}}
  }
  const i=driverIds.indexOf(id)
  const stop=wave(t,13.5,21.47,.27)
  return {yaw:-.53*stop+.085*wave(t,20.28,21.44,.12)*Math.sin(11*t),pitch:.035*stop,
    face:{angry:stop*(i===0?.42:.94),surprised:i===0?.78*stop:0,lookRight:.58*stop,press:1}}
}

async function castOne(id,car,file,poses){
  const model=await new GLTFLoader().register(parser=>new VRMLoaderPlugin(parser)).loadAsync(url(file))
  const actor=model.scene,vrm=model.userData.vrm,em=vrm.expressionManager
  const bone=k=>vrm.humanoid.getRawBoneNode(k)??actor.getObjectByName(k)
  const hero=id==='van'||id==='kei'
  const spec=car.getObjectByName(hero?'Car':'World').userData
  vrm.lookAt?.update(0)
  const values=id==='kei'?minase(bone,model.parser.json):{}
  if(id==='van')kanamori(bone,poses)
  if(hero)actor.position.fromArray(spec.driver_hip).sub(bone('hips').position)
  else drivingMob(actor,bone,spec)
  actor.traverse(o=>{
    if(!o.isMesh)return
    o.frustumCulled=false
    o.castShadow=true
    for(const m of [o.material].flat())m.toneMapped=false
  })
  const group=new T.Group()
  group.name={van:'KanamoriV2',kei:'MinaseV6'}[id]??id+'VRM'
  const webbing=hero?belt(spec,id==='van'):mobBelt(spec)
  webbing.name='SeatBelt'
  group.add(actor,webbing)
  car.add(group)
  const watch=id==='van'?await wrist(bone):null
  const head=bone('head'),neck=bone('neck'),h=head.rotation.clone(),n=neck.rotation.clone()
  function pose(t,{watchTime,faces}={}){
    const {yaw,pitch,face}=expression(id,t)
    head.rotation.copy(h)
    neck.rotation.copy(n)
    head.rotation.y+=.74*yaw
    neck.rotation.y+=.26*yaw
    head.rotation.x+=pitch
    em.resetValues()
    const blink=1-fade(Math.abs(((t+.68+(id==='kei'?1.13:0))%3.97)-3.43),.013,.095)
    const e={...values,...face,blink,aa:0,ih:0,ou:0,ee:0,oh:0,...faces?.[id]}
    if(e.aa||e.ih||e.ou||e.ee||e.oh||e.haa)e.press=0
    for(const [key,value] of Object.entries(e))if(em.getExpression(key))em.setValue(key,value)
    em.update()
    // During silent previews expressions may raise brows but not part the lips.
    if(!faces?.[id])actor.traverse(o=>{
      if(!o.morphTargetDictionary||!/(lip|mouth|tongue|teeth)/i.test(o.name+' '+o.parent?.name))return
      for(const k of ['notice','surprised','sad','angry','happy','worried','firm']){
        const i=o.morphTargetDictionary[k]
        if(i!==undefined)o.morphTargetInfluences[i]=0
      }
    })
    watch?.setTime(watchTime??11*3600+55*60+t+211*fade(t,50,83))
  }
  return {group,actor,bone,webbing,watch,pose,vrm,source:file}
}

export function background(template,root,index,precise=false){
  const group=template.clone()
  const data=root.getObjectByName('World').userData
  const [w,,l]=data.size
  if(precise)group.position.fromArray(data.standin_origin)
  else if(data.radius>.37){
    const k=w/2/1.216
    group.position.set(-.60*k,1.132*k,(l-.19)*.5-1.283*k)
    group.scale.setScalar(k)
  }else group.position.set(-w*.2235,0,root.name==='wagon'?.025:0)
  group.name=precise?'StandIn':'BackgroundDriver'
  group.traverse(o=>{
    if(o.material?.name==='Shirt'){
      o.material=o.material.clone()
      o.material.color.setHex([0x545f74,0x7fb8cb,0x657760,0xc8baa2,0x62454c][index%5])
    }
  })
  root.add(group)
  return group
}

// Articulate just the provisional head. The embedded belt, arms and hands
// stay planted in the driver's seat and no extra driver is placed underneath.
function standIn(id,car,template){
  const i=driverIds.indexOf(id)
  const group=background(template,car,i,true)
  const head=new T.Group()
  head.name='LookRight'
  head.position.set(0,1.054,.069)
  const parts=[]
  group.traverse(o=>{if(['Skin','Hair'].includes(o.material?.name))parts.push(o)})
  group.add(head)
  for(const body of parts){
    const g=body.geometry,p=g.attributes.position,idx=g.index.array
    const keep=[],move=[]
    for(let j=0;j<idx.length;j+=3){
      const tri=[idx[j],idx[j+1],idx[j+2]]
      const chosen=body.material.name==='Hair'||tri.every(k=>p.getY(k)>1.031)
      ;(chosen?move:keep).push(...tri)
    }
    if(move.length){
      const copy=body.clone()
      copy.geometry=g.clone()
      copy.geometry.setIndex(move)
      copy.position.sub(head.position)
      if(copy.material.name==='Hair'){
        copy.material=copy.material.clone()
        copy.material.color.setHex([0x241e22,0x5a3023,0xa9abaa][i])
      }
      head.add(copy)
    }
    body.geometry=g.clone();body.geometry.setIndex(keep);body.visible=keep.length>0
  }
  const dark=new T.MeshStandardMaterial({color:0x3b2522})
  const add=(geo,x,y,z,material=dark)=>{
    const m=new T.Mesh(geo,material)
    m.position.set(x,y,z).sub(head.position)
    head.add(m)
    return m
  }
  for(const s of [-1,1]){
    if(i===0)add(new T.TorusGeometry(.033,.0033,6,24),s*.041,1.175,.205)
    if(i===1)add(new T.SphereGeometry(.054,12,9),s*.072,1.16,.064).scale.set(.69,2.31,1.68)
    add(new T.BoxGeometry(.039,.008,.01),s*.041,1.207,.188).rotation.z=s*.31
  }
  if(!i)add(new T.BoxGeometry(.023,.004,.007),0,1.176,.205)
  add(new T.BoxGeometry(.04,.004,.006),0,1.11,.197)
  return {group,actor:group,source:'../merge3d/out/driver.glb',pose(t){
    const {yaw,pitch}=expression(id,t)
    head.rotation.set(pitch,yaw,0)
  }}
}

export async function seatCast(cars,template,mobs={}){
  const {poses}=await (await fetch(url('../cpp_avatar/kanamori/out/poses.json'))).json()
  const people={}
  for(const id of ['van','kei',...driverIds]){
    const mob=driverIds.includes(id)
    const file=mob?(mobs===true?files[id]:mobs[id]):files[id]
    people[id]=file?await castOne(id,cars[id],file,poses):standIn(id,cars[id],template)
  }
  return people
}
