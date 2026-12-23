import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet } from './stage.mjs'
import { cameraFor } from './cameras.mjs'

export async function studio({width=432,height=768,quality=1536,canvas,actors=true,traffic=true,preview=false}={}){
  const renderer=new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'})
  renderer.setSize(width,height,false)
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(45,width/height,.02,280)
  const light=await daylight(scene,renderer,quality)
  scene.environmentIntensity=.76
  scene.fog=new T.FogExp2(0xd8e2ef,.009)
  const set=await createSet({actors,traffic})
  scene.add(set.root)
  const bounce=new T.PointLight(0xfff4e6,0,2.4)
  scene.add(bounce)
  function render(s){
    set.pose(s)
    const view=cameraFor(set,s)
    camera.position.fromArray(view.eye)
    camera.up.set(0,view.top?0:1,view.top?1:0)
    camera.lookAt(...view.at)
    camera.fov=view.fov
    camera.near=view.near??(view.top?.5:.023)
    camera.updateProjectionMatrix()
    light.focus(view.at,view.radius??8)
    light.sun.position.fromArray(view.at).addScaledVector(new T.Vector3(-.625,1.28,-.67),51)
    light.sun.intensity=3.1
    bounce.intensity=view.fill??0
    bounce.position.copy(camera.position)
    bounce.position.y+=.17
    const glass=[]
    if(view.glass) for(const obj of [set.kei,set.wagon]) for(const m of obj.glass){
      glass.push([m,m.opacity]);m.opacity=.058
    }
    if(set.cast){const c=set.cast;c.minase.group.visible=!view.top&&s.name!=='pov';if(view.inner)c.kirara.group.visible=c.police.root.visible=false}
    renderer.render(scene,camera)
    for(const [m,opacity] of glass) m.opacity=opacity
    if(set.cast) set.cast.police.root.visible=true
    return s
  }
  return {scene,set,camera,renderer,render,light}
}
