// The live look shader and skeleton. Vary time and the four linked hair joints.
import * as T from 'three'
import {load,stage,finish} from '../look/studio.mjs'
export async function motion({name='motion',w=490,h=706,ss=1.6,times=[0,1.4,3.1]}) {
  const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
  r.setSize(w*ss,h*ss)
  r.shadowMap.enabled=true
  r.shadowMap.type=T.VSMShadowMap
  r.toneMapping=T.NoToneMapping
  const s=new T.Scene(),cam=new T.PerspectiveCamera(22,w/h,.05,20)
  stage(s)
  const hair=await load(r,'/cpp_avatar/v8/hair/preview.glb')
  const body=await load(r,'/cpp_avatar/v8/body/body.glb')
  s.add(hair.S,body.S)
  body.S.getObjectByName('leftUpperArm').rotation.z=-1.15
  body.S.getObjectByName('rightUpperArm').rotation.z=1.15
  const canvas=new OffscreenCanvas(w*times.length,h*2),ctx=canvas.getContext('2d')
  for(const [i,t] of times.entries()) {
    hair.info.light.uTime.value=t
    for(const [j,k] of ['HairNape','HairMid','HairEnds','HairTip'].entries()) {
      const a=t*1.93-.42*j
      hair.S.getObjectByName(k).rotation.set(.006*Math.sin(a),.048*Math.cos(a),.027*Math.sin(a))
    }
    for(const [j,[yaw,y,d]] of [[-19,1.487,1.125],[163,1.326,2.049]].entries()){
      const ang=yaw*Math.PI/180
      cam.position.set(d*Math.sin(ang),y,d*Math.cos(ang))
      cam.lookAt(0,y,0)
      r.render(s,cam)
      ctx.drawImage(finish(r.domElement,w,h),i*w,j*h)
    }
  }
  const b=await canvas.convertToBlob({type:'image/jpeg',quality:.965})
  return {[name]:await new Promise(run=>{const f=new FileReader();f.onload=()=>run(f.result);f.readAsDataURL(b)})}
}

