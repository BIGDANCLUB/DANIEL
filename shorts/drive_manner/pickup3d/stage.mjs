import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, contact } from '../highway3d/studio.mjs'
import { controls } from '../cars3d/rig.js'
import { wagonRig } from '../wagon3d/rig.mjs'
import { lamps } from '../merge3d/lights.mjs'
import { sample, duration, cuts, cues, at, ease } from './timeline.mjs'

const url=p=>new URL(p,import.meta.url).href
const load=async p=>finish((await new GLTFLoader().loadAsync(url(p))).scene)
export const line=[
  ['wagon',0,0],['kei',.5,-5.7],['yellow',1.3,-11.2],['van',1.3,-17.4],
  ['blue',1.3,-22.77,0x547694],['last',1.3,-27.76,0xe78959]
]

function car(model,id,x,z,color){
  const root=finish(model.clone())
  root.name=id
  const wagon=id==='wagon'
  const glass=new Set()
  root.traverse(o=>{
    if(!o.isMesh) return
    const m=o.material
    if(color&&m.name==='Body'){
      o.material=m.clone()
      o.material.color.setHex(color)
    }
    if(['Privacy','Glass','Windshield'].includes(m.name)){
      o.material=m.clone()
      o.material.opacity=m.name==='Privacy'?(wagon?.32:.53):.16
      glass.add(o.material)
    }
  })
  const rig=wagon?wagonRig(root):controls(root)
  const spec=rig.car.userData
  const [w,,d]=spec.size_m
  contact(root,0,0,1.63*w,1.33*d,.008,.83)
  for(const [a,,b] of Object.values(spec.wheels.centers)) contact(root,a,b,.69,.95,.009,.95)
  root.position.set(x,.001,z)
  if(wagon){
    rig.door(0)
    rig.passengerDoor(0)
    rig.window(0)
  }else lamps(root,id==='van'?'van':'kei').set({brake:true,signal:'off',phase:0})
  return {id,root,rig,spec,glass:[...glass],z}
}

// The set owns a private instance of every VRM and all editable materials.
// No prior episode is imported as a complete set.
export async function createSet({actors=true,traffic=true}={}){
  const root=new T.Group()
  root.name='DM008'
  const road=await load('./out/pickup.glb')
  root.add(road)
  const models={}
  for(const [key,path] of Object.entries({wagon:'./out/wagon_empty.glb',kei:'../cars3d/out/kei_mint.glb',yellow:'../cars3d/out/kei_yellow.glb',van:'../cars3d/out/van.glb'}))
    models[key]=await load(path)
  const queue=line.map(args=>car(models[args[0]]??models.kei,...args))
  const [wagon,kei,,, ,last]=queue
  root.add(...queue.map(c=>c.root))
  const cast=actors?await (await import('./cast.mjs')).createActors(root,queue,traffic):null
  const layout=road.getObjectByName('World').userData
  function pose(seconds,options={}){
    const s=sample(seconds)
    s.lamps=wagon.rig.lights({seconds:s.seconds,hazards:true})
    const finish=at('28',1.92)
    const offset=-6.6*(1-ease(s.seconds,at('28'),finish))
    last.root.visible=s.seconds>=at('28')
    last.root.position.z=last.z+offset
    last.rig.travel(6.6+offset)
    cast?.pose(s,options)
    root.updateMatrixWorld(true)
    return s
  }
  pose(0)
  return {root,road,wagon,kei,queue,last,layout,cast,pose,cuts,cues,duration}
}
