import * as T from 'three'
import { createSet } from './stage.mjs'

const views = [
  ['Open',[7.26,2.42,26.68],[7.18,3.66,12.25],54],
  ['Open',[-6,34,6],[-6,0,1],48],
  ['Closed',[0,2.58,17.65],[0,1.15,10.5],33],
  ['Closed',[0,3.75,.75],[2.25,1.44,11.6],37],
  ['Closed',[5.2,2.6,18.35],[5.2,2.6,12.55],34],
  ['Closed',[-15,5.4,-8],[.2,1.5,11],41],
  ['Onsen',[300,1.65,3.4],[300,1.64,-3],46],
  ['Closed',[12.6,2.05,19.6],[12.6,3.15,14.45],76],
  ['Closed',[5.2,2.6,6.8],[5.2,2.6,12.55],34],
  ['Closed',[0,2.1,16],[0,.9,11],46,.5],
  ['Closed',[12.6,2.41,-4.8],[12.6,3.92,-17.5],46],
  ['Closed',[-4.92,3.54,13.22],[-4.92,3.38,12.16],28],
  ['Closed',[0,1.54,13.25],[0,0,14.9],51,1,['Goza']]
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
  stage.props.Goza.position.set(0,0,14.9)
  for (const gate of [0,.25,.5,.75,1]) {
    stage.pose({mode:'Closed',gate})
    for (const [leaf,side] of [[stage.gateL,-1],[stage.gateR,1]]) {
      const tip=leaf.localToWorld(new T.Vector3(-side*2.49,0,0))
      if (Math.abs(tip.z-11+2.49*Math.sin(gate*Math.PI/2))>.0001 ||
          Math.abs(tip.x-side*(2.5-2.49*Math.cos(gate*Math.PI/2)))>.0001)
        throw Error('Hinge '+leaf.name)
      if (gate===1 && Math.abs(tip.x)<1.18) throw Error('Van clearance')
    }
  }
  const skyShader=sky.material.fragmentShader
  const items=['Broom','Suitcase','BagA','BagB','Megaphone','Manju']
  for (const name of items) {
    const b=new T.Box3().setFromObject(stage.props[name])
    const c=b.getCenter(new T.Vector3())
    const size=Math.max(...b.getSize(new T.Vector3()).toArray())
    const pos=c.clone().addScaledVector(new T.Vector3(...({
      Manju:[.44,1.41,1.19], Megaphone:[1.42,.431,1.25], Broom:[.63,.32,1.75]
    }[name]??[.61,.45,1.68])),size)
    views.push(['Closed',pos.toArray(),c.toArray(),39,0,[name]])
  }
  const hemi=scene.children.find(o=>o.isHemisphereLight)
  views.push(['Closed',[-3.05,1.64,16.45],[-2.98,.88,11],35])
  for (const id of ids) {
    const [mode,p,t,fov,gate,props]=views[id]
    stage.pose({mode,gate,props})
    if (stage.open.visible!==(mode==='Open') || stage.closed.visible!==(mode==='Closed') ||
        stage.onsen.visible!==(mode==='Onsen') || stage.get('PlateL').visible!==stage.closed.visible ||
        stage.get('Torii').visible===stage.onsen.visible) throw Error('Mode '+mode)
    if (id>=13 && id<19) {
      for (const o of stage.get('World').children) o.visible=o.name==='Props'
    }
    const dusk=id===5
    sky.material.fragmentShader=dusk?skyShader.replace('.83,.91,1.', '1.,.55,.26').replace('.068,.353,.82','.19,.23,.48'):skyShader
    sky.material.needsUpdate=true
    sun.color.setHex(dusk?0xff9843:0xffefd6)
    sun.intensity=dusk?4.4:2.58
    hemi.intensity=dusk?1.1:1.85
    scene.fog.color.setHex(dusk?0xffc5a1:0xd7e6f5)
    const camera=new T.PerspectiveCamera(fov,1.6,id >= 13 && id < 19 ? .004 : .12,280)
    camera.position.fromArray(p)
    camera.lookAt(...t)
    sky.position.copy(camera.position)
    sun.target.position.fromArray(t)
    sun.position.copy(sun.target.position).add(dusk ? new T.Vector3(39,17,9) : new T.Vector3(-21,39,26))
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
