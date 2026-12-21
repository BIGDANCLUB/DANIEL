import * as T from 'three'
import { createSet,dashcam } from './stage.mjs'
import { sample, cues } from './motion.mjs'
import { edit, atFrame, count } from './edit.mjs'

function assert(ok,note){ if(!ok)throw Error(note) }
const round=x=>Math.round(x*10000)/10000
function box(state,bounds) {
  const r=[Math.cos(state.yaw||0),-Math.sin(state.yaw||0)]
  const f=[-r[1],r[0]]
  const half=[(bounds[1][0]-bounds[0][0])/2,(bounds[1][2]-bounds[0][2])/2]
  const mid=(bounds[0][2]+bounds[1][2])/2
  return {r,f,half,x:state.x+f[0]*mid,z:state.z+f[1]*mid}
}
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]
function clearance(a,b){
  // Separating axes for the two full rectangles, including mirrors.
  const center=[b.x-a.x,b.z-a.z]
  const span=(o,n)=>Math.abs(dot(o.r,n))*o.half[0]+Math.abs(dot(o.f,n))*o.half[1]
  return Math.max(...[a.r,a.f,b.r,b.f].map(n=>Math.abs(dot(center,n))-span(a,n)-span(b,n)))
}
function bounds(root,select=()=>true){
  root.updateWorldMatrix(true,true)
  const inv=root.matrixWorld.clone().invert()
  const q=new T.Vector3(),m=new T.Matrix4(),b=new T.Box3()
  root.traverse(o=>{
    if(!o.isMesh||!select(o)||o.material?.name==='Contact')return
    if(o.isSkinnedMesh)o.skeleton.update()
    m.multiplyMatrices(inv,o.matrixWorld)
    for(let j=0;j<o.geometry.attributes.position.count;j++)b.expandByPoint(o.getVertexPosition(j,q).applyMatrix4(m))
  })
  return [b.min.toArray(),b.max.toArray()]
}
function occupantFree(node){
  if(node.isSkinnedMesh)return false
  for(let k=node;k;k=k.parent)
    if(['Husband','Kirara_StandIn','Minase'].includes(k.name))return false
  return true
}
function collisions(wBounds,kBounds){
  const hz=120, limit=edit.at(-1).to
  let nearest=Infinity,closestTime=0,traffic=Infinity,afterStop=Infinity,driverToGap=Infinity
  let merges=0,lanePasses=0
  let before=sample(0)
  for(let j=0;j<=Math.ceil(hz*limit);j++){
    const t=j/hz, s=sample(t),w=box(s.wagon,wBounds),k=box(s.kei,kBounds)
    const sep=clearance(w,k)
    // Reserve additional space for the small nose dive while braking.
    assert(sep-.03*(s.wagon.pitch>0||s.kei.pitch>0)>.2,'impact at '+t)
    if(sep<nearest){nearest=sep;closestTime=t}
    if(t>=cues.keiStop)afterStop=Math.min(afterStop,sep)
    assert(k.z>=before.kei.z+(kBounds[0][2]+kBounds[1][2])*.5-.01,'kei reversed')
    if(before.wagon.z<before.kei.z&&s.wagon.z>=s.kei.z){
      assert(s.wagon.x< -3.25 && s.kei.x>=0,'wrong lane')
      merges++
    }
    const cars=[w,k]
    if(s.patrol.visible)cars.push(box(s.patrol,[[-1.16,0,-2.65],[1.16,1.9,2.65]]))
    for(const c of s.traffic){
      const b=box(c,[[-1.16,0,-2.59],[1.16,1.9,2.59]])
      for(const other of cars)traffic=Math.min(traffic,clearance(b,other))
      cars.push(b)
      if(t>=cues.keiStop && Math.abs(c.z)<12 && Math.abs(c.yaw)<1){
        assert(c.x===-3.5,'traffic in stopped lane at '+t)
        if(c.z>=0&&c.z<c.distance/t/hz)lanePasses++
      }
    }
    if(t>=cues.stepOut[1]){
      // Centre of the walking figure including a 30 cm lateral allowance.
      const {worldX:x,worldZ:z}=s.driver
      assert(x-.3> -1.75,'driver in moving lane')
      if(z< w.z-w.half[1] && z>k.z+k.half[1]){
        driverToGap=Math.min(driverToGap,x-.3-Math.max(k.x+k.half[0],w.x+w.half[0]))
      }
      if(z>=w.z && Math.abs(x-w.x)<w.half[0])assert(z>w.z+w.half[1]+.3,'walked through bonnet')
      if(t>=cues.walk[1])assert(Math.abs(z-.059)<.005&&x>k.x+k.half[0],'wrong window')
    }
    before=s
  }
  assert(traffic>0 && lanePasses>=2,'background clearance')
  assert(merges===1&&driverToGap>.2,'path')
  return {hz,seconds:limit,combinedPasses:merges,closestTime,minimumSeparatingAxis_m:round(nearest),
    stoppedGap_m:round(afterStop),trafficClearance_m:round(traffic),rightLanePasses:lanePasses,
    distanceFromWalkToBumperGap_m:round(driverToGap)}
}

export async function check(){
  const set=await createSet()
  const {kei,wagon,driver,man}=set
  const kw=bounds(kei.root,occupantFree),ww=bounds(wagon.root,occupantFree)
  const results=collisions(ww,kw)
  const info={...results,wagonBounds:ww,keiBounds:kw,cues}
  assert(ww[1][1]<2 && Math.abs(ww[0][1])<.001,'wagon height')
  const pane=kei.root.getObjectByName('Pane_1_2')
  const closed=pane.matrix.clone()
  const state=(t)=>set.pose(t).state
  const w=wagon.rig,channel=(signal,seconds=0)=>w.lights({signal,seconds})
  const a=channel('left'),b=channel('right'),h=w.lights({hazards:true})
  assert(a.Turn_L>0&&a.Turn_R===0&&b.Turn_L===0&&b.Turn_R>0&&h.Turn_R>0&&h.Turn_L>0,'signals')
  assert(channel('both',.51).Turn_L===0 && w.lights({headlights:true}).Beam>0,'lamp off or beam')
  for(const name of ['ChildSeat','FivePointHarness','Sunshade','SleepingChild','Blanket','BabyInCar']){
    assert(wagon.root.getObjectByName(name)?.visible,'missing '+name)
  }
  const seated=state(3.11)
  const hip=man.bone('hips').getWorldPosition(new T.Vector3())
  info.husbandHip=wagon.suspended.worldToLocal(hip).toArray().map(round)
  const forward=state(11.382)
  const brake=set.pose(forward)
  assert(brake.wagonLamps.Brake>1&&brake.wagonLamps.CentreStop>1&&brake.keiLamps.brake,'brakes')
  assert(seated.kei.z>seated.wagon.z && forward.kei.z<forward.wagon.z,'dashcam order')
  const cam=new T.PerspectiveCamera()
  const tag=wagon.root.getObjectByName('BabyInCar')
  const tagPosition=tag.geometry.getAttribute('position')
  function measure(t,dir){
    state(t)
    const {eye,at,fov}=dashcam(kei,dir)
    Object.assign(cam,{near:.187,far:395,aspect:16/9,fov})
    cam.position.fromArray(eye)
    cam.lookAt(...at);cam.updateProjectionMatrix();cam.updateMatrixWorld()
    const bb=new T.Box3()
    for(let j=0;j<tagPosition.count;j++)
      bb.expandByPoint(new T.Vector3().fromBufferAttribute(tagPosition,j).applyMatrix4(tag.matrixWorld).project(cam))
    assert(bb.min.x> -1&&bb.max.x<1&&bb.min.y> -1&&bb.max.y<1,'framing')
    return {widthAt720p:round(640*(bb.max.x-bb.min.x)),heightAt720p:round(360*(bb.max.y-bb.min.y))}
  }
  info.sticker=measure(cues.keiStop,'front')
  assert(info.sticker.widthAt720p>=170,'sticker too small')
  const open=state(12.6)
  assert(!w.pane.visible && open.door>1.05 && wagon.root.getObjectByName('Door_R').rotation.y>1.05,'door or window')
  state(13.89)
  assert(w.pane.visible && w.pane.position.y<-.02,'partial glass')
  w.passengerDoor(.76)
  assert(wagon.root.getObjectByName('Door_L').rotation.y===-.76,'second door')
  w.passengerDoor(0)
  state(22.64)
  const tip=driver.limbs[0].finger.getWorldPosition(new T.Vector3())
  info.pointingFingerFromKeiCenter=kei.root.worldToLocal(tip).toArray().map(round)
  assert(info.pointingFingerFromKeiCenter[0]>.786,'pointing through glass')
  assert(!set.patrol.visible&&man.group.visible&&man.belt.visible,'pre-cut')
  state(30.66)
  assert(set.patrol.visible&&set.officer.root.visible&&man.group.visible && man.belt.visible,'post-cut')
  assert(pane.visible&&pane.matrix.equals(closed)&&w.pane.visible&&w.pane.position.y===0,'window reset')
  assert(wagon.root.getObjectByName('Door_R').rotation.y===0,'door reset')
  assert(!sample(24.999).patrol.visible && sample(25).patrol.z<-6,'patrol cut')
  for(let i=0;i<count;i++){
    const {name,t}=atFrame(i)
    const {wagon,kei}=sample(t)
    if(name.startsWith('rear'))assert(kei.z>wagon.z,'wrong rear clip')
    if(name.startsWith('front'))assert(kei.z<wagon.z,'wrong front clip')
  }
  return info
}
