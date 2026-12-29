/* Optional adjustment for the old, baked, empty-handed standing takes.
   Call after setting the raw joint quaternions. Steering uses pose.mjs instead. */
import * as T from 'three'
import {applyShape} from '../../v7hands/shapes.mjs'
const stand=new Set(['Notice','Waiting','Turn','CallStaff','Vowels','RaiseHand'])
const rad=Math.PI/180
export function adjustStandingTake(root,take){
 if(!stand.has(take))return false
 const b=name=>root.getObjectByName(name)
 for(const [side,s] of [['left',1],['right',-1]]){
  const upper=b(side+'UpperArm'),lower=b(side+'LowerArm'),wrist=b(side+'Hand')
  const e=new T.Euler().setFromQuaternion(upper.quaternion,'ZXY')
  const down=-s*e.z/rad
  if(down>73){
   e.z=-s*(73+4*Math.tanh((down-73)/4))*rad
   if(s*e.y>0)e.y*=.30
  }
  const raised=take==='RaiseHand'&&side==='right'
  if(raised){
   // Transfer the roll component without rotating the hand in world space.
   const {x,w}=lower.quaternion
   const roll=new T.Quaternion(x,0,0,w).normalize()
   const t=T.MathUtils.smoothstep(74-down,0,26)
   const adj=new T.Quaternion().slerp(roll,.7*t)
   lower.quaternion.multiply(adj.clone().invert())
   wrist.quaternion.premultiply(adj)
   applyShape(b,side,'soft','wave',t)
  }else applyShape(b,side,'soft')
  upper.quaternion.setFromEuler(e)
  if(take==='RaiseHand'&&side==='right'){
   // Share the deepest flexion between shoulder and elbow. Keep the original
   // palm frame after both rotations have changed.
   const x=new T.Vector3(1,0,0),d=x.clone().applyQuaternion(lower.quaternion)
   const theta=Math.acos(T.MathUtils.clamp(d.x,-1,1))/rad
   if(theta>85){
    const bend=85+7*Math.tanh((theta-85)/7)
    const swing=new T.Quaternion().setFromUnitVectors(x,d)
    const palm=upper.quaternion.clone().multiply(lower.quaternion).multiply(wrist.quaternion)
    const delta=new T.Quaternion().slerp(swing,(theta-bend)/theta)
    upper.quaternion.multiply(new T.Quaternion().slerp(delta,.52))
    lower.quaternion.premultiply(delta.invert())
    wrist.quaternion.copy(upper.quaternion).multiply(lower.quaternion).invert().multiply(palm)
   }
  }
 }
 root.updateMatrixWorld(true)
 return true
}
