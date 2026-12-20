import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { daylight, finish, contact } from '../highway3d/studio.mjs'
import { controls } from '../cars3d/rig.js'
import { lamps } from './lights.mjs'
import { bumpers } from './impact.mjs'
import { inspectBumpers } from './checks.mjs'
import { lateral, contactSpan } from './motion.mjs'

export async function showroom(quick) {
  const renderer = new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
  const scene = new T.Scene()
  const light = await daylight(scene,renderer,quick?1024:2560)
  scene.background=new T.Color(0xd6e2ec)
  scene.fog = new T.FogExp2(0xd6e2ec,.049)
  const plane=new T.Mesh(new T.PlaneGeometry(200,200),new T.MeshStandardMaterial({color:0x969fad,roughness:.83}))
  plane.rotation.x=-Math.PI/2
  plane.receiveShadow=true
  scene.add(plane)
  const loader = new GLTFLoader()
  const car=async path=>{
    const root=finish((await loader.loadAsync(path)).scene)
    const rig=controls(root)
    contact(root,0,0,3.22,6.89)
    for(const [x,,z] of Object.values(rig.car.userData.wheels.centers))contact(root,x,z,.68,.9,.008,.95)
    scene.add(root)
    return root
  }
  const sedan=await car('/merge3d/out/luxury_sedan.glb')
  const drive=controls(sedan)
  const lights=lamps(sedan,'sedan')
  async function shot(name,from,at,span,w=1600,h=1000,perspective=false) {
    plane.visible = !(from[1] < 1.18 && !perspective)
    const aspect=w/h
    const camera=perspective?new T.PerspectiveCamera(span,aspect,.03,200):
      new T.OrthographicCamera(-span*aspect/2,span*aspect/2,span/2,-span/2,.015,200)
    camera.position.fromArray(from)
    if(from[1]>7)camera.up.set(0,0,1)
    camera.lookAt(...at)
    renderer.setSize(w/(quick?2:1),h/(quick?2:1))
    light.focus(at,perspective?4:Math.min(6,span*.87))
    renderer.render(scene,camera)
    await window.saveFrame(name,renderer.domElement.toDataURL('image/jpeg',.971))
  }
  return {car,sedan,drive,lights,shot,scene,renderer}
}

export async function proof(only,quick) {
  const {car,sedan,lights,shot,drive}=await showroom(quick)
  const van=await car('/cars3d/out/van.glb')
  const damage=bumpers(van,sedan)
  const take=(name,...args)=>!only.length||only.includes(name)?shot(name,...args):null
  van.visible=false
  await take('front',[-4.52,2.08,5.8],[0,.723,.32],24,1700,1040,true)
  await take('side',[-8,1.02,.1],[0,.8,.1],2.29,1920,748)
  await take('rear',[0,1.077,-6],[0,.794,0],1.884,1440,1120)
  await take('top',[0,10,.1],[0,0,.1],5.84,1000,1820)
  await take('back',[4,2.37,-5.83],[0,.72,-.13],25,1700,1060,true)
  drive.door(1.08)
  await take('door',[-4,2,-1],[-.3,.655,.06],39,1500,960,true)
  drive.door(0)
  lights.set({brake:true})
  await take('brake',[0,1.27,-5],[0,.76,0],1.952,1440,970)
  const on=lights.set({brake:true,signal:'both',phase:.1})
  await take('hazard',[0,1.27,-5],[0,.76,0],1.952,1440,970)
  await take('signal',[-2,1.48,5.5],[0,.732,.26],1.96,1600,940)
  const off=lights.set({brake:true,signal:'both',phase:.51})
  if (!on.left||!on.right||!on.brake||off.left||off.right||!off.brake)throw Error('Lamp timing')
  lights.set()
  for(const value of [0,.5,1]){
    damage.set(value)
    await take('scuff'+value*100,[-.79,.563,-4.07],[-.355,.409,-2.462],.341,1320,736)
  }
  van.visible=true
  van.position.x=1.39
  sedan.position.x=-1.39
  await take('pair',[0,10,.08],[0,0,.08],5.936,1720,1860)
  sedan.position.set(0,0,0)
  van.position.set(-lateral,0,-contactSpan+.019)
  await take('touch',[-6.8,1.04,-2.466],[0,.64,-2.48],2.065,1720,906)
  if(only.length)return
  const contactTest=inspectBumpers({van,sedan,damage})
  return {lampCircuits:Object.fromEntries(Object.entries(lights.bank).map(([k,v])=>[k,v.length])),on,off,contactTest}
}
