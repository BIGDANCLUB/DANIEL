import * as T from 'three'
import { createSet } from './stage.mjs'

const views = [
  ['Lot',[-3.6,2.35,20.3],[-3.55,2.13,12.5],36],
  ['Lot',[15.6,9,17],[0,.26,-1.9],45],
  ['Plowed',[0,31,.001],[0,0,0],45],
  ['Plowed',[-4.5,1.45,5.8],[.5,.39,.42],46],
  ['Path',[5.2,8.8,-7],[0,0,5.5],43],
  ['Plowed',[-4,2.3,5.75],[-5.2,2.04,12.55],39],
  ['Lot',[8.58,2.09,17.42],[4.65,1.03,14],43,true],
  ['Onsen',[300,1.65,3.4],[300,1.64,-3],46],
  ['Lot',[22,5,6],[17,.5,-6],49],
  ['Plowed',[1.87,.44,3.8],[1.38,.11,3.36],48],
  ['Lot',[2,3,-7],[6,3,-19],48],
  ['Lot',[0,6,-16],[0,.9,9],55]
]
export async function render({ids=[0,1,2,3,4,5,6,7],w=640}) {
  const stage=await createSet(), scene=new T.Scene(), out={}
  const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
  renderer.setSize(w,w*.625)
  renderer.shadowMap.enabled=true
  renderer.shadowMap.type=T.PCFShadowMap
  const sky=new T.Mesh(new T.SphereGeometry(210,36,26), new T.ShaderMaterial({
    side:T.BackSide,depthWrite:false,vertexShader:
    'varying float h; void main(){h=position.y/210.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader:`varying float h; void main(){ gl_FragColor=vec4(mix(vec3(.83,.91,1.),vec3(.068,.353,.82),smoothstep(-.12,.5,h)),1.);
    #include <colorspace_fragment>
    }`
  }))
  const sun=new T.DirectionalLight(0xffefd6,2.58)
  sun.castShadow=true
  sun.shadow.mapSize.setScalar(1536)
  sun.shadow.bias=-.00009
  scene.add(stage.root,sky,sun,sun.target,new T.HemisphereLight(0xe4f2ff,0xffdec0,1.85))
  scene.fog=new T.FogExp2(0xd7e6f5,.011)
  // Isolated detail views use the same geometry and the real hand pivots.
  const items = ['Suitcase','BagA','BagB','Hoe','Megaphone','Tenugui','BootL','BootR','Yunomi','Mikan','Manju']
  for (const name of items) {
    const o=stage.props[name]
    if (!o) throw Error(name)
    const box=new T.Box3().setFromObject(o)
    const c=box.getCenter(new T.Vector3()), size=box.getSize(new T.Vector3())
    const view=c.clone().addScaledVector(new T.Vector3(.84,.62,1.66),Math.max(...size.toArray()))
    if(name==='Megaphone') view.copy(c).add(new T.Vector3(.82,.17,.43))
    if(name==='Yunomi'||name==='Manju') view.copy(c).add(new T.Vector3(.37,1.55,1.24).multiplyScalar(Math.max(...size.toArray())))
    if(name==='Hoe') view.copy(c).add(new T.Vector3(2.1,.42,1.47))
    views.push(['Props',view.toArray(),c.toArray(),39])
  }
  for (let i=0;i<8;i++) {
    const a=i*Math.PI/4
    views.push([['Lot','Plowed','Path','Lot','Plowed','Path','Lot','Plowed'][i],
      [Math.sin(a)*20,10,Math.cos(a)*20],[0,.42,0],54,true])
  }
  for (const id of ids) {
    const [mode,p,t,fov,tractor]=views[id]
    stage.pose({mode,tractor,props:mode==='Props' ? [items[id-12]] : []})
    const active=[stage.lot,stage.plowed,stage.path,stage.get('ExitRows'),stage.onsen]
      .map(o=>Number(o.visible)).join('')
    if (active!==({Lot:'10010',Plowed:'01010',Path:'01100',Onsen:'00011',Props:'10010'})[mode])
      throw Error('Unexpected visible objects in '+mode)
    if (mode==='Props') {
      for (const child of stage.get('World').children) child.visible=child.name==='Props'
    }
    const camera=new T.PerspectiveCamera(fov,1.6,.045,280)
    camera.position.fromArray(p)
    camera.lookAt(...t)
    sky.position.copy(camera.position)
    sun.target.position.fromArray(t)
    sun.position.copy(sun.target.position).add(new T.Vector3(24,35,22))
    const r=Math.min(32,camera.position.distanceTo(sun.target.position)*1.25+1.3)
    sun.shadow.normalBias=.00056*r
    Object.assign(sun.shadow.camera,{left:-r,right:r,bottom:-r,top:r,near:.1,far:110})
    sun.shadow.camera.updateProjectionMatrix()
    renderer.render(scene,camera)
    out['view'+id]=renderer.domElement.toDataURL('image/jpeg',.95)
  }
  renderer.dispose()
  return out
}
