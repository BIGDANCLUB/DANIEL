// Keep a single WebGL context. Only one render is in flight at a time.
import * as T from 'three'
import { load, stage, finish } from '../look/studio.mjs'
export async function review({hair, body, views, drive, ss=1.5, times={}}) {
  const r=new T.WebGLRenderer({antialias:true, preserveDrawingBuffer:true})
  const w=1200
  r.setSize(w*ss,w*ss)
  r.shadowMap.enabled=true
  r.shadowMap.type=T.VSMShadowMap
  r.toneMapping=T.NoToneMapping
  const scene=new T.Scene(), cam=new T.PerspectiveCamera(16,1,.05,30)
  stage(scene)
  const a=await load(r,hair), b=await load(r,body)
  const result={}
  scene.add(a.S,b.S)
  const rad=x=>x*Math.PI/180
  const start=performance.now()
  for(const [key,[yaw,pitch,y,field,roll,x]] of Object.entries(views)) {
    const seated=key==='drive'||key.startsWith('seated')
    const turn=key==='seated_l' ? -40 : key==='seated_r' ? 40 : key==='seated_back' ? -40 : 0
    for(const model of [a,b]) {
      const root=model.S
      const {uScene,uKeyC,uKeyD,uAmb,uTime}=model.info.light
      uScene.value=seated?.22:1
      uKeyC.value.set(...(seated?[2.08,1.84,1.62]:[0,0,0]))
      uAmb.value.set(...(seated?[1.22,1.13,1.18]:[0,0,0]))
      uKeyD.value.set(...(seated?[-.55,.85,.9]:[-.4,.75,.8])).normalize()
      uTime.value=seated?4.5:(times[key]??0)
      root.traverse(o=>{
        if(o.isBone){
          o.quaternion.identity()
          if(seated){
            if(drive[o.name])o.quaternion.fromArray(drive[o.name])
            if(o.name==='head')o.rotation.y=.7*rad(turn)
            if(o.name==='neck')o.rotation.y=.3*rad(turn)
          }else if(/UpperArm$/.test(o.name)){
            o.rotation.z=o.name.startsWith('left')?-1.15:1.15
          }
        }
        const i=o.morphTargetDictionary?.seatDrape
        if(i!==undefined)o.morphTargetInfluences[i]=Number(seated)
      })
      root.updateMatrixWorld(true)
    }
    const d=field*.5/Math.tan(rad(cam.fov/2)), A=rad(yaw), B=rad(pitch)
    cam.position.set(x+d*Math.sin(A)*Math.cos(B), y+d*Math.sin(B),d*Math.cos(A)*Math.cos(B))
    cam.lookAt(x,y,0)
    cam.rotateZ(-rad(roll))
    r.render(scene,cam)
    const blob=await finish(r.domElement,w,w).convertToBlob({type:'image/jpeg',quality:.97})
    result[key]=await new Promise(done=>{const f=new FileReader();f.onload=()=>done(f.result);f.readAsDataURL(blob)})
  }
  console.log('views',Object.keys(views).join(' '),'ms',Math.round(performance.now()-start),'miss',JSON.stringify([...a.info.miss,...b.info.miss]))
  r.dispose()
  return result
}
