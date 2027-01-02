import {clearance} from "./clearance.mjs"
import * as T from 'three'
import { loadCar } from '../../cars_v2/load.mjs'
import { sorikomi } from './driver.mjs'
import { applyLook } from './look.mjs'
export async function driving(scene,r,sun){
  const sedan=await loadCar('sedan',{color:0x090b10,glass:{Windshield:.137,Glass:.23,Privacy:.35}})
  scene.add(sedan)
  const car=sedan.getObjectByName('Car'),d=await sorikomi(car)
  applyLook(d.actor,{sun})
  const door=car.getObjectByName('Door_R')
  door.traverse(o=>{if(o.material?.name==='Glass')o.visible=false})
  d.pose({},{smug:.83})
  const vector=new T.Vector3()
  const bounds=new T.Box3()
  const inv=car.matrixWorld.clone().invert()
  d.actor.traverse(o=>{
    if(!o.isSkinnedMesh || !/Buzz|Face|Ears/.test(o.name))return
    const toCar=inv.clone().multiply(o.matrixWorld)
    for(let i=0;i<o.geometry.attributes.position.count;i++)bounds.expandByPoint(o.getVertexPosition(i,vector).applyMatrix4(toCar))
  })
  console.log('head in Car',JSON.stringify(bounds))
  const pos=(key)=>d.actor.getObjectByName("right"+key).getWorldPosition(vector).applyMatrix4(inv).toArray().map(v=>v.toFixed(4)).join()
  for(const k of ["Hand","IndexProximal","IndexIntermediate","IndexDistal","ThumbDistal","Foot"])console.log(k,pos(k))
  console.log("clearance",JSON.stringify(clearance(car,d.actor)))
  const shot=async(name,pos,target,fov,w=850,h=580)=>{
    r.setSize(w,h)
    const cam=new T.PerspectiveCamera(fov,w/h,.008,50)
    cam.position.fromArray(pos)
    cam.lookAt(...target)
    r.render(scene,cam)
    await window.save(name+'.jpg',r.domElement.toDataURL('image/jpeg',.95))
  }
  await shot('cabin',[-.43,1.156,.828],[-.438,1.035,0],47)
  await shot('window',[-1.54,1.216,.31],[-.408,1.052,.107],33)
  await shot('rear',[.00,1.57,-6.21],[0,1.02,-.85],17)
  await shot('grip',[-.65,1.224,.695],[-.609,.91,.49],39)
  await shot('belt',[-.082,1.28,.53],[-.438,.909,.071],66)
}
