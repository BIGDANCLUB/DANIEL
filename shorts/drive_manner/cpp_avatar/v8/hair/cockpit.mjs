// Use the episode's car, actor, steering-wheel IK, cameras and lights.
export async function check({vrm}) {
  globalThis.MINASE_V8=vrm
  const {studio}=await import('/evac3d/views.mjs')
  const st=await studio({width:1200,height:1200,quality:1280})
  const driver=st.set.cast.Mi
  const output={}
  const realPose=driver.pose
  let yaw=0
  driver.pose=args=>realPose({...args,look:[0,yaw*Math.PI/180,0]})
  for(const [view,angle,time] of [['mLeft',0,4.5],['mClose',0,.6],['mF',-40,7.2],['mF',40,13.05]]){
    yaw=angle
    st.render({id:'02', t:time, ct:1.1, u:.5, cueU:1.1, name:view, mouth:{minase:{amp:.45,w:{aa:.3}}}})
    output['car_'+view+'_'+angle]=st.renderer.domElement.toDataURL('image/jpeg',.97)
    if(view==='mLeft'){
      output.wheel={}
      for(const side of ['left','right'])for(const suffix of ['Shoulder','UpperArm','LowerArm','Hand']){
        const key=side+suffix
        output.wheel[key]=driver.bone(key).quaternion.toArray()
      }
      const morphs={}
      driver.S.traverse(o=>{
        if(o.userData.line || !o.isMesh || !o.material?.name?.startsWith('Hair')) return
        const i=o.morphTargetDictionary?.seatDrape
        if(i!==undefined)morphs[o.name]=o.morphTargetInfluences[i]
      })
      output.drape=morphs
    }
  }
  return output
}
