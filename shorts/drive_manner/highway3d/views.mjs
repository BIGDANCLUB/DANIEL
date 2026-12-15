import * as T from 'three'
import {finish,model,daylight} from './studio.mjs'

const scene=new T.Scene()
const render=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
const camera=new T.PerspectiveCamera(45,1,.044,1250)
const views={
  road:[[5.3,1.42,-4],[2.8,2.6,33],52],
  verge:[[9.35,1.61,-4],[4,1.1,6],53],
  plan:[[5.6,36,-18],[-1,0,3],49],
  rail:[[5.71,.93,4],[6.54,.663,8.11],53],
  guide:[[2.1,1.6,33],[1.36,5,59],34],
}
let options,light
export async function start(opts){
  options=opts
  const names=opts.requested.length?opts.requested:Object.keys(views)
  light=await daylight(scene,render,opts.fast?1536:3072)
  scene.add(finish(await model('highway')))
  return names
}
export async function draw(name) {
  const [eye,at,fov,w=1350,h=900,near=.045,span=34]=views[name]
  const k=options.fast?.52:1
  render.setSize(Math.round(k*w),Math.round(k*h))
  Object.assign(camera,{aspect:w/h,fov,near})
  camera.position.fromArray(eye)
  camera.lookAt(...at)
  camera.updateProjectionMatrix()
  light.focus(at,span)
  render.render(scene,camera)
  const data=render.domElement.toDataURL('image/jpeg',.95).split(',')[1]
  return {name,data,triangles:render.info.render.triangles}
}
