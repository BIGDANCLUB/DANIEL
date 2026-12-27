// Pose targets in metres relative to the driver's hips. The car frame and
// IK callback come from minaseDriver. Only the raw finger joints are keyed.
import * as T from 'three'
import {applyShape} from './shapes.mjs'
import {wheelGoal} from './grip.mjs'
const V=(...p)=>new T.Vector3(...p)
const Q=()=>new T.Quaternion()
const mix=(a,b,t)=>a+(b-a)*t
const ease=(t,a=0,b=1)=>{const u=Math.min(1,Math.max(0,(t-a)/(b-a)));return u*u*(3-2*u)}
const step=(t,a,b,c,d)=>ease(t,a,b)*(1-ease(t,c,d))
const interp=(a,b,u)=>V(...a).lerp(V(...b),u).toArray()
export function reachHand(b,reach,sd,[dest,pole,forward,thumb]){
  reach(sd,dest,pole,forward,thumb,0)
  // Transfer twist about the long axis while preserving the hand world frame.
  const hand=b(sd+'Hand'),lo=b(sd+'LowerArm')
  const {x,w}=hand.quaternion
  const roll=new T.Quaternion(x,0,0,w).normalize()
  lo.quaternion.multiply(roll)
  hand.quaternion.premultiply(roll.invert())
}
function frame(goal){
  const x=V(...goal[2]).normalize().negate()
  const y=V(...goal[3]).cross(x).normalize()
  return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,x.clone().cross(y)))
}
function between(a,b,t){
  const q=frame(a).slerp(frame(b),t)
  return [interp(a[0],b[0],t),interp(a[1],b[1],t),
    V(-1,0,0).applyQuaternion(q).toArray(),V(0,0,1).applyQuaternion(q).toArray()]
}
// x distance, height and depth from the head bone, finger axis, thumb axis.
const goals={
 cover:[.081,-.079,.148,[.665,.75,-.16],[-.72,.65,-.26]],
 soft:[.151,-.065,.177,[.12,.86,.39],[.05,.55,-1]],
 open:[.145,-.004,.107,[-.05,1,-.13],[1,0,-.15]],
 fist:[.136,.006,.128,[-.26,1,-.12],[1,0,.015]],
 point:[.139,-.009,.117,[.10,1,-.09],[1,0,.01]],
 peace:[.133,-.011,.120,[-.16,1,-.21],[1,0,.09]],
 wave:[.136,-.004,.104,[-.21,1,-.12],[1,0,.13]]
}
function key(name,spec,head,wave){
 if(name==='wheel')return wheelGoal('right',spec)
 const [x,y,z,f,d]=goals[name]
 const p=name==='cover'?[-.7,-1,1]:[-.34,-1,1]
 if(name==='wave')return [[-x+.006*wave,head.y+y+.003*wave,head.z+z],p,[wave*.25-.09,1,-.13],[1,0,.18*wave]]
 return [[-x,head.y+y,head.z+z],p,f,d]
}
const keys=[
 [0,'wheel'],[.47,'wheel'],[1.66,'cover'],[2.10,'cover'],
 [2.61,'soft'],[3.14,'open'],[3.45,'open'],[4.03,'fist'],[4.38,'fist'],
 [4.92,'point'],[5.30,'point'],[5.78,'peace'],[6.20,'peace'],[6.78,'wave'],[8,'wave']
]
function timing(t){
 const i=keys.findIndex(([sec])=>sec>t)
 if(i<=0)return ['wave','wave',0]
 const [start,a]=keys[i-1],[end,b]=keys[i]
 return [a,b,ease(t,start,end)]
}
export const stills={open:3.32,point:5.1,peace:6.02,fist:4.18,cover:1.92,wave:7.32,wheel:.1}
export function perform(driver,spec,head,t){
 const b=driver.bone,[a,c,u]=timing(t)
 const wave=Math.sin((t-6.74)*Math.PI*2.63)*step(t,6.2,6.76,7.75,8.27)
 const from=key(a,spec,head,wave),to=key(c,spec,head,wave)
 let target=between(from,to,u)
 let fingers=[a,c,u]
 if(a==='wheel'&&c==='cover'){
   // First release fingers and clear the rim. The hand then travels toward
   // the face as the wrist turns. Avoid interpolating through the steering wheel.
   const lifted=between(from,to,0)
   lifted[0]=V(...from[0]).addScaledVector(V(...from[2]),-.016).addScaledVector(V(...from[3]).cross(V(...from[2])).normalize(),-.035).toArray()
   if(t<.79)target=between(from,lifted,ease(t,.55,.79))
   else target=between(lifted,to,ease(t,.79,1.66))
   const k=step(t,.79,1.14,1.14,1.66)
   target[0][0]-=.046*k
   target[0][1]-=.026*k
   fingers=t<1?['wheel','soft',ease(t,.47,.67),ease(t,.78,1.00)]:['soft','cover',ease(t,1.02,1.61)]
 }
 const mouth=step(t,.77,1.75,2.1,2.6),end=step(t,5.3,6.5,8,9)
 const blink=Math.max(...[1.33,3.77,6.53].map(a=>step(t,a-.08,a,a+.016,a+.106)))
 const look=[.018+.026*Math.sin(3*t)+.032*mouth,-.036*Math.sin(1.8*t),-.01+.055*Math.sin(t*1.6)-.072*end]
 driver.pose({t,look,face:{happy:.046+.048*end,blink},act:reach=>{
  reachHand(b,reach,'left',wheelGoal('left',spec))
  applyShape(b,'left','wheel')
  reachHand(b,reach,'right',target)
  applyShape(b,'right',...fingers)
  // The little finger uncurls first to clear the near edge.
  b('rightLittleProximal').rotation.z-=.16*step(t,.47,.65,.68,.94)
 }})
}
export function cameraPose(camera,head,H,t,aspect,square){
 const hi=square?1:ease(t,.49,1.67)
 const ref=H.clone().add(head)
 camera.position.copy(ref).add(V(mix(-.032,0,hi),mix(.014,.079,hi),.8))
 const target=ref.clone().add(V(mix(-.054,-.045,hi),mix(-.001,.055,hi),mix(.43,.10,hi)))
 camera.aspect=aspect
 camera.fov=square?28:mix(43,35,hi)
 camera.lookAt(target)
 camera.updateProjectionMatrix()
}
