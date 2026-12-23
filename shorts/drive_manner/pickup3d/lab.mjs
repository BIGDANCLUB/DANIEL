import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {VRMLoaderPlugin} from '@pixiv/three-vrm'
import {galmomPlayer} from '../cpp_avatar/galmom/player.mjs'
export async function measure(){
  const g=await new GLTFLoader().register(p=>new VRMLoaderPlugin(p)).loadAsync('/cpp_avatar/galmom/out/galmom_v1.vrm')
  const pl=galmomPlayer(g);pl.seek('Rant',0,{})
  const out={bones:{},parts:[]},r=g.scene
  for(const k of ['hips','spine','chest','upperChest','neck','head','leftShoulder','leftUpperArm','leftLowerArm','leftHand','leftMiddleProximal','leftUpperLeg','leftLowerLeg'])out.bones[k]=r.getObjectByName(k)?.getWorldPosition(new T.Vector3()).toArray().map(v=>+v.toFixed(3))
  const sl={},v=new T.Vector3()
  r.traverse(o=>{if(!o.isMesh)return;const n=o.geometry.attributes.position.count,box=new T.Box3();for(let i=0;i<n;i++){o.getVertexPosition(i,v);o.localToWorld(v);box.expandByPoint(v)
    if(v.x>.02&&v.x<.30&&v.y>.9&&v.y<1.62&&!/(arm|hand|finger|sleeve)/i.test(o.name)){const key=Math.round(v.y/.06)*6+'/'+Math.round(v.x/.06)*6;const s=(sl[key]??=[-9,'']);if(v.z>s[0]){s[0]=+v.z.toFixed(3);s[1]=o.name.slice(0,14)+'|'+[o.material].flat()[0].name.slice(0,14)}}}
    out.parts.push([o.name,[o.material].flat().map(m=>m.name+':'+m.type).join(),n,box.min.toArray().map(x=>+x.toFixed(2)),box.max.toArray().map(x=>+x.toFixed(2))])})
  out.front=sl;return out}
function rig(w,h){const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(w,h);r.setClearColor(0xe9eef2);return r}
export async function sheet({list,file='turn',cols=4,w=420,h=560}){
  const {loadChild}=await import('./child.mjs');const c=await loadChild(),s=new T.Scene();s.add(c.root)
  const r=rig(w,h),cam=new T.PerspectiveCamera(20,w/h,.01,20),cv=document.createElement('canvas');cv.width=w*cols;cv.height=h*Math.ceil(list.length/cols);const x=cv.getContext('2d')
  list.forEach(([yaw,pitch,d,y],i)=>{cam.position.set(Math.sin(yaw)*Math.cos(pitch)*d,y+Math.sin(pitch)*d,Math.cos(yaw)*Math.cos(pitch)*d);cam.lookAt(0,y,.03);r.render(s,cam);x.drawImage(r.domElement,(i%cols)*w,Math.floor(i/cols)*h)})
  return {[file]:cv.toDataURL('image/jpeg',.92)}
}
export async function hug({list,poses,file='hug',cols=4,w=420,h=640,hold}){
  const {kiraraWithChild,HOLD}=await import('./hug.mjs');Object.assign(HOLD,hold||{});const k=await kiraraWithChild(),s=new T.Scene();s.add(k.group,new T.AmbientLight(0xffffff,1.6));const sun=new T.DirectionalLight(0xffffff,2);sun.position.set(-2,4,3);s.add(sun)
  const r=rig(w,h),cam=new T.PerspectiveCamera(20,w/h,.01,20),cv=document.createElement('canvas'),n=list.length*poses.length;cv.width=w*cols;cv.height=h*Math.ceil(n/cols);const x=cv.getContext('2d');let i=0
  for(const p of poses){k.pose(p);for(const [yaw,pitch,d,y] of list){cam.position.set(Math.sin(yaw)*Math.cos(pitch)*d,y+Math.sin(pitch)*d,.08+Math.cos(yaw)*Math.cos(pitch)*d);cam.lookAt(0,y,.08);r.render(s,cam);x.drawImage(r.domElement,(i%cols)*w,Math.floor(i/cols)*h);i++}}
  return {[file]:cv.toDataURL('image/jpeg',.92)}
}
