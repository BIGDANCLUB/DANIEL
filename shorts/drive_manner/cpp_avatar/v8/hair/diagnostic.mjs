import * as T from 'three'
import {load,finish} from '../look/studio.mjs'
export async function diagnose({ids, angles=[-90,-60,0,0], name='debug'}) {
  const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true}),w=512,h=508
  r.setSize(w,h)
  const scene=new T.Scene()
  scene.background=new T.Color('#f0f3fc')
  const m=await load(r,'/cpp_avatar/v8/hair/preview.glb',false)
  scene.add(m.S)
  m.S.traverse(o=>{
    if(!o.isMesh)return
    const a=o.geometry.getAttribute('color')
    if(o.material.name.startsWith('Hair')){
      const c=new Float32Array(a.count*3)
      for(let i=0;i<a.count;i++)new T.Color(ids[Math.round(a.getZ(i)*255)]??'#1e1d3a').toArray(c,i*3)
      o.geometry.setAttribute('color',new T.BufferAttribute(c,3))
      o.material=new T.MeshBasicMaterial({side:T.DoubleSide,vertexColors:true})
    }else{
      o.geometry.deleteAttribute('color')
      o.material=new T.MeshBasicMaterial({color:o.name.startsWith('Face')?'#e6ceb8':o.name.startsWith('Ear')?'#d3a78e':'#9e8276'})
    }
  })
  const cam=new T.PerspectiveCamera(22,w/h,.04,20)
  const O=new OffscreenCanvas(w*2,h*2),X=O.getContext('2d')
  for(let i=0;i<4;i++){
    const a=angles[i]*Math.PI/180,d=.566,y=i<2?1.578:1.606,b=i===2?.61:i===3?1.15:0
    cam.position.set(d*Math.sin(a)*Math.cos(b),y+d*Math.sin(b),d*Math.cos(a)*Math.cos(b))
    cam.lookAt(0,y,0)
    r.render(scene,cam)
    X.drawImage(finish(r.domElement,w,h,0),w*(i%2),h*Math.floor(i/2))
  }
  const b=await O.convertToBlob({type:'image/jpeg',quality:.94})
  return {[name]:await new Promise(k=>{let f=new FileReader();f.onload=()=>k(f.result);f.readAsDataURL(b)})}
}
