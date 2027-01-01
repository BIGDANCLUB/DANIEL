import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { finish, daylight, contact } from '../highway3d/studio.mjs'
import { applyCarLook } from '../cars_v2/paint.mjs'
export function slide(snow,fraction){
  const roof=snow.getObjectByName('RoofSnow')
  roof.morphTargetInfluences[roof.morphTargetDictionary.thin]=0
 const t=T.MathUtils.clamp(fraction,0,1)*6
  for(const [i,key] of ['creepContact','creep','foldContact','fold','slideContact','slide'].entries())
    roof.morphTargetInfluences[roof.morphTargetDictionary[key]]=Math.max(0,1-Math.abs(t-i-1))
}
export function lights(town,main,side='Red'){
  for(const road of ['Main','Opposite','East','West'])for(const color of ['Green','Yellow','Red']){
    const lens=town.getObjectByName(road+color)
    lens.material.emissiveIntensity=(color=== (['Main','Opposite'].includes(road)?main:side))?5:0
  }
}
export async function review(selection){
 const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
 renderer.setSize(1080,720,false)
 const scene=new T.Scene(), camera=new T.PerspectiveCamera(40,1.5,.025,390)
 const light=await daylight(scene,renderer,2048)
 scene.fog=new T.FogExp2(0xd9e9f7,.015)
 const load=async path=>finish((await new GLTFLoader().loadAsync('/'+path+'.glb')).scene)
 const set=key=>load('snow3d/out/'+key)
 const van=await load('cars_v2/out/van_v2')
 const compact=await load('exit3d/out/mob2_compact')
 await applyCarLook(van,{glass:{Windshield:.215,Glass:.26}})
 await applyCarLook(compact)
 const snow=await set('vansnow'), small=await set('compactsnow'),props=await set('props')
 contact(van,0,0,2.98,6.122,.004,.91);contact(compact,0,0,2.72,5.05,.004,.91)
 van.add(snow);compact.add(small)
 scene.add(van,compact,props)
 const n=k=>snow.getObjectByName(k)
 n('HeadSnow').visible=false
 const town=selection.includes('test')?null:await set('town')
 if(town) {scene.add(town);lights(town,'Red','Green')}
 const shots={
 lot:[[-91.68,3.3,-6.07],[-86.46,1.22,-13.58],34,11],
 hole:[[-88.93,2.37,-9.64],[-87.77,1.63,-12.18],34,4],
 road:[[-51,2.46,1.43],[-58.45,1.45,-1.91],40,25],
 stop:[[1.15,3.19,-3.01],[10,1.99,-1.36],42,23],
 slide:[[13.87,2.94,-4.5],[11.16,1.48,-1.74],35,6],
 tree:[[4.74,2.73,-1.47],[-2.81,2.29,-5.65],43,13],
 fold:[[-91.63,2.18,-12.24],[-87.7,1.58,-13.30],37,6],
 compact:[[-81,2.2,-10.85],[-84.4,1.25,-13.5],34,6],
 kit:[[-87.7,1.34,-8],[-87.7,.59,-10.65],37,5],
 }
 const selected=selection.filter(s=>s in shots)
 for(const key of selected.length?selected:['lot','hole','road','stop','slide','tree']){
 const [eye,at,fov,radius]=shots[key]
 const parked=['lot','hole','fold','compact','kit'].includes(key), fallen=['slide','tree'].includes(key)
 van.position.fromArray(parked?[-87.7,0,-13.6]:key==='road'?[-58.5,0,-1.65]:key==='tree'?[-2.6,0,-5.43]:[9.63,0,-1.65])
 van.rotation.y=parked?0:Math.PI/2
 compact.position.set(-84.4,0,-13.6)
 props.position.set(-87.7,0,-10.65)
 props.visible=key==='kit'
 props.getObjectByName('Brush').position.set(-.79,.189,.15)
 for(let i=0;i<3;i++)props.getObjectByName('Clump'+'ABC'[i]).position.set(.02+.37*i,.1,.57)
 n('GlassFrost').visible=!fallen
 n('RoofLeft').visible=fallen
 n('SnowWiper').visible=key==='slide'
 slide(snow,fallen?1:key==='fold'?.66:0)
 camera.position.fromArray(eye); camera.lookAt(...at);camera.fov=fov;camera.updateProjectionMatrix()
 light.focus(at,radius)
 light.sun.position.fromArray(at).addScaledVector(new T.Vector3(-.76,1.09,.49),50)
 renderer.render(scene,camera)
 await window.save(key,renderer.domElement.toDataURL('image/jpeg',.955))
 console.log(key)
 }
 renderer.dispose()
}
