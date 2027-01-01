import * as T from 'three'
import { daylight,contact } from '../../highway3d/studio.mjs'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { coatMinase,coatDriver } from './look.mjs'
const r = new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
const scene=new T.Scene()
let m,car,ground
export async function start(){
 m=await coatMinase()
 scene.add(m.actor)
 const {focus,sun}=await daylight(scene,r,1536)
 focus([0,.95,0],1.22)
 sun.position.set(-31,27,42);sun.intensity=2.03;scene.add(new T.HemisphereLight(0xfff7fa,0xffeef1,.75))
 scene.background=new T.Color('#aec6d9')
 ground=new T.Group()
 scene.add(ground)
 contact(ground,0,0,.87,.55,.001,.57)
 const em=m.vrm.expressionManager
 for(const [key,ch] of Object.entries(em.expressionMap)){
 em.resetValues();em.setValue(key,1);em.update()
 if(!ch.binds.some(b=>b.primitives?.some(o=>o.morphTargetInfluences[b.index]>.001)))throw Error(key)
 }
}
export async function vehicle(){
 const car=(await new GLTFLoader().loadAsync('/exit3d/out/mob2_compact.glb')).scene
 const W=car.getObjectByName('World')
 car.traverse(o=>{if(o.isMesh&&o!==W)o.visible=o.parent.name==='SteeringWheel'||(o.parent.name==='Trim'&&['Twill','Piping','Stitch'].includes(o.material.name))})
 if(W.isMesh)W.layers.set(2);const d=await coatDriver(car)
 car.position.fromArray(W.userData.driver_hip).negate()
 car.position.y+=.53
 car.updateMatrixWorld(true)
 return {car,d}
}
export async function draw(i,scale){
 const drive=i===4||i===9
 if(drive&&!car){car=(await vehicle()).car;scene.add(car)}
 if(car)car.visible=drive
 ground.visible=!drive
 m.actor.visible=!drive
 m.pose(({3:'raise',5:'walk',6:'reach'})[i]||'stand',i===3?{notice:.38}:i===5?{smile:.5}:{smile:.22})
 const [angle,y,z,span,w,h,tilt]=[
 [0,.834,0,1.79,800,1440,.04],
 [33,1.193,0,1.025,920,1240,.045],
 [90,.839,0,1.79,800,1440,.045],
 [-24,1.31,.05,1.24,960,1280,.06],
 [51,.76,.15,1.13,1230,1150,.28],
 [-37,.837,.01,1.8,880,1440,.04],
 [60,1.24,.16,1.02,960,1000,.1],
 [169,1.18,0,1.05,900,1120,.09],
 [5,1.28,.05,.54,960,1024,.1],
 [87,.65,.18,1.38,1100,1200,.06]
 ][i]
 const a=angle*Math.PI/180,d=span*w/h
 const cam=new T.OrthographicCamera(-d/2,d/2,span/2,-span/2,.02,12)
 cam.position.set(4*Math.sin(a),y+tilt*4,z+4*Math.cos(a))
 cam.lookAt(0,y,z)
 r.setSize(w*scale,h*scale)
 r.render(scene,cam)
 return r.domElement.toDataURL('image/jpeg',.96)
}
