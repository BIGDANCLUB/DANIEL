// DM-007. Apply to the unposed VRM in a right-hand-drive World node.
import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { seated,referenceSeat } from './rig.mjs'

const vec=a=>new T.Vector3().fromArray(a)
const smooth=T.MathUtils.smoothstep
const curve=(t,a,b,c,d)=>smooth(t,a,b)*(1-smooth(t,c,d))
export const cars=['mob1_sedan','mob2_compact','kei_truck']
const duration=1.5

// Separate the startled look from the vowel, so the brows remain tense
// when the jaw closes. The group reaction is only a small shake of the head.
export function reaction(id,t,cut=7+id){
  const together=cut===12
  if(cut===0)return {yaw:0,pitch:0,roll:0,face:{blink:curve(t%4.11,2.01,2.08,2.11,2.2)}}
  const a=together?.14:[0,.23,.16,.26][id]
  const peak=a+[0,.152,.114,.156][id]
  const end=together?.98:[0,1.08,.91,1.18][id]
  const open=smooth(t,a,peak)*(1-.24*smooth(t,peak+.065,end-.21))*(1-smooth(t,end-.21,end))
  const turn=together?1:curve(t,.012,.292,1.15,1.484)
  const hold=together?1:curve(t,.006,.128,1.06,1.347)
  const strong=curve(t,a-.122,peak-.044,end+.035,end+.32)
  const glance=hold*[0,.75,.72,.93][id]
  const bend=together?.097*curve(t,.13,.305,1.03,1.308)*Math.sin((t-.23)*10.87+id*.328):0
  const lift=curve(t,a-.04,peak+.02,end-.31,end+.1)
  const blink=curve(t,1.278,1.348,1.366,1.461)
  return {
    yaw:(together?-.19:[0,-.363,-.615,-.548][id])*turn+bend,
    pitch:[0,-.061,-.038,.061][id]*lift,
    roll:[0,.019,-.05,.015][id]*strong,
    face:{haa:strong,aa:open,angry:.52*(1-strong)*turn,lookRight:glance*(together?.46:1),blink},
  }
}

export function belt(spec,id){
  const obj=new T.Group()
  obj.name='DriverBelt'
  obj.position.fromArray(spec.driver_hip)
  const web=new T.MeshStandardMaterial({color:0x292933,side:T.DoubleSide,roughness:.92})
  const line=new T.MeshStandardMaterial({color:0x575964,roughness:.84})
  const shoulder=id===3?-.253:id===2?-.316:-.349
  const latch=id===3?.251:.271
  const thickness=[0,.0,.02,.02][id]
  function band(points,lap){
    const path=new T.CatmullRomCurve3(points.map(vec))
    const pos=[],indices=[],edges=[[],[]]
    for(let j=0;j<=72;j++){
      const t=j/72,p=path.getPointAt(t),along=path.getTangentAt(t)
      const across=lap?vec([0,1,-.49]):vec([.97,.76,0])
      across.addScaledVector(along,-across.dot(along)).normalize()
      for(let k=0;k<2;k++){
        const v=p.clone().addScaledVector(across,(k-.5)*.045)
        edges[k].push(v)
        pos.push(...v.toArray())
      }
      const n=j*2
      if(n>0)indices.push(n-2,n-1,n,n-1,n+1,n)
    }
    const geo=new T.BufferGeometry()
    geo.setAttribute('position',new T.Float32BufferAttribute(pos,3))
    geo.setIndex(indices)
    geo.computeVertexNormals()
    const strip=new T.Mesh(geo,web)
    strip.name=lap?'Lap':'Shoulder'
    strip.castShadow=true
    obj.add(strip)
    for(const e of edges)obj.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(e),72,.00113,6),line))
  }
  band([[shoulder,.522,-.172],[-.218,.542,-.091],[-.153,.553,.004],[-.121,.517,.119],
          [-.094,.458,.169+thickness],[-.046,.39,.191+thickness],
          [.016,.302,.178+thickness],[.09,.214,.142+thickness],
          [.157,.135,.124],[.212,.065,.086],[latch,.034,.009]],false)
  band([[-.227,-.036,-.032],[-.201,.038,.066],[-.165,.11,.132],[-.077,.148,.169],
        [.054,.142,.172],[.16,.112,.128],[.22,.061,.075],[latch,.034,.009]],true)
  return obj
}

export function driverPlayer(asset,spec=referenceSeat){
  const actor=asset.scene,vrm=asset.userData.vrm
  const baked=asset.parser.json.extras.driver,id=baked.id
  const bone=k=>vrm.humanoid.getRawBoneNode(k)
  const group=new T.Group()
  group.name='mob'+id
  vrm.humanoid.autoUpdateHumanBones=false
  actor.traverse(o=>{
    if(!o.isMesh)return
    o.frustumCulled=false
    o.castShadow=true
    for(const m of [o.material].flat())m.toneMapped=false
  })
  const hip=vec(spec.driver_hip)
  const matches=vec(spec.steering_center).sub(hip).distanceTo(vec(referenceSeat.steering_center))<1e-6
    && vec(spec.steering_axis).distanceTo(vec(referenceSeat.steering_axis))<1e-6
    && Math.abs(spec.steering_radius-referenceSeat.steering_radius)<1e-6
    && Math.abs(spec.floor_y-hip.y-referenceSeat.floor_y)<1e-6
  const data=matches?baked:seated(T,bone,id,spec)
  const webbing=belt(spec,id)
  group.add(actor,webbing)
  actor.position.copy(hip).add(vec(data.offset)).sub(bone('hips').position)
  const entries=Object.entries(data.rotations).map(([name,q])=>[bone(name),q])
  function pose(t,cut=7+id,face={}){
    for(const [joint,q] of entries)joint.quaternion.fromArray(q)
    const state=reaction(id,t,cut)
    for(const [key,w] of [['neck',.32],['head',.68]]){
      const joint=bone(key)
      joint.quaternion.multiply(new T.Quaternion().setFromEuler(new T.Euler(w*state.pitch,w*state.yaw,w*state.roll,'YXZ')))
    }
    const em=vrm.expressionManager
    em.resetValues()
    for(const [key,value] of Object.entries({...state.face,...face}))em.setValue(key,value)
    em.update()
    group.updateMatrixWorld(true)
    return state
  }
  pose(0,0)
  return {group,actor,webbing,vrm,pose,bone,id,data,duration}
}

export async function driver(car,id){
  const asset=await new GLTFLoader().register(parser=>new VRMLoaderPlugin(parser))
    .loadAsync(new URL('./out/mob'+id+'_v1.vrm',import.meta.url).href)
  const world=car.getObjectByName('World')??car
  const player=driverPlayer(asset,world.userData)
  world.add(player.group)
  return player
}
