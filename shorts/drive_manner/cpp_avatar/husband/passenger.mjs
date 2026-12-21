import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'

const smooth = T.MathUtils.smoothstep

function seatbelt(hip) {
  const group=new T.Group()
  group.name='Fastened_rear_right'
  group.position.fromArray(hip)
  const web=new T.MeshStandardMaterial({color:0x222630,roughness:.83,side:T.DoubleSide})
  const edge=new T.MeshStandardMaterial({color:0x4e5058,roughness:.7})
  function band(path,lap) {
    const curve=new T.CatmullRomCurve3(path.map(a=>new T.Vector3(...a)))
    const vertices=[], indices=[], rails=[[],[]]
    for(let i=0;i<=64;i++) {
      const t=i/64, p=curve.getPointAt(t), along=curve.getTangentAt(t)
      const across=lap ? new T.Vector3(0,1,-.51) : new T.Vector3(.96,.72,-.014)
      across.addScaledVector(along,-across.dot(along)).normalize()
      for(let j=0;j<2;j++){
        const q=p.clone().addScaledVector(across,(j-.5)*.044)
        vertices.push(...q.toArray())
        rails[j].push(q)
      }
      const n=i*2
      if(i) indices.push(n-2,n-1,n,n,n-1,n+1)
    }
    const g=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(vertices,3))
    g.setIndex(indices);g.computeVertexNormals()
    group.add(new T.Mesh(g,web))
    for (const rail of rails) group.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(rail),64,.0012,6),edge))
  }
  band([[-.323,.715,-.25],[-.207,.583,-.132],[-.142,.493,-.012],[-.119,.466,.106],[-.093,.411,.155],[-.057,.337,.169],[.012,.25,.148],[.088,.172,.129],[.178,.091,.124],[.235,.012,.067]])
  band([[-.247,-.045,-.096],[-.22,.032,.054],[-.177,.086,.144],[-.061,.116,.164],[.087,.101,.166],[.182,.073,.14],[.235,.012,.067]],true)
  for (const [color,y] of [[0x21212b,-.017],[0xbc3529,.014]]) {
    const m=new T.Mesh(new T.BoxGeometry(.048,color===0xbc3529?.014:.061,.069),new T.MeshStandardMaterial({color}))
    m.position.set(.24,y,.06)
    group.add(m)
  }
  return group
}

export async function passenger(car) {
  const gltf=await new GLTFLoader().register(p=>new VRMLoaderPlugin(p))
    .loadAsync(new URL('./out/husband_v1.vrm',import.meta.url).href)
  const {radians,rotationOrder,expressions}=gltf.parser.json.extras.husbandPose
  const actor=gltf.scene, vrm=gltf.userData.vrm
  vrm.update(0)
  const bone=k=>actor.getObjectByName(k)
  const hip=car.userData.seats.find(v=>v.row===2 && v.position==='right').hip
  actor.traverse(o=>{
    if(!o.isMesh)return
    o.frustumCulled=false
    o.castShadow=true
    for(const m of [o.material].flat())m.toneMapped=false
  })
  actor.position.fromArray(hip).sub(bone('hips').position)
  const group=new T.Group(), belt=seatbelt(hip)
  group.name='Husband'
  group.add(actor,belt)
  car.add(group)
  function pose(t,shrink=0) {
    for (const [name,r] of Object.entries(radians)) bone(name).rotation.set(...r,rotationOrder)
    const head=bone('head'), em=vrm.expressionManager
    const watch=.5+.5*Math.cos(1.24*t)
    head.rotation.y+=.22*watch
    head.rotation.x+=.055*watch+.12*shrink
    head.rotation.z-=.032*shrink
    bone('neck').rotation.x+=.064*shrink
    bone('upperChest').rotation.x+=.044*shrink+.009*Math.sin(t*3)
    em.resetValues()
    for (const [k,v] of Object.entries(expressions))em.setValue(k,v)
    em.setValue('blink',1-smooth(Math.abs(((t+1.95)%4.57)-2.285),.02,.126))
    em.update()
  }
  pose(0)
  return {group,actor,vrm,pose,belt,bone}
}
