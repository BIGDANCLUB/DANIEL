import * as T from 'three'
import { daylight } from '../highway3d/studio.mjs'
import { createSet } from './stage.mjs'
import { followers,afterExit } from './motion.mjs'

const V=p=>new T.Vector3(...p)
const shot=(eye,at,fov,detail={})=>({eye,at,fov,...detail})
const local=(id,eye,at,fov,options)=>shot(eye,at,fov,{local:id,...options})
const bird=(x,z,h,fov=47)=>shot([x,h,z],[x,0,z],fov,{above:true,radius:h*.59})
const face=(id,eye,at,fov)=>local(id,eye,at,fov,{fill:.163,inner:true})
const tint={fill:.101,inner:true}
export const stills={
  opening:.86,tail:1.57,mint:2.34,minase:2.81,front:3.74,watch:4.04,
  fly:5.13,window:6.04,brakes:9.11,amber:12.71,plead:13.98,
  mob1:16.22,mob2:17.51,mob3:14.76,lorryBed:15.25,creep:19.62,
  leftMirror:19.63,blink1:20.6,blink2:20.9,blink3:21.3,roll:23.864,
  stop:26.87,approach:27.92,mirror:28.681,mirrorOff:28.4,
  flashA:28.68,cab:29.33,flashB:29.71,warning:30.66,hazards:34.49,
  flashC:30.689,flashD:31.446,flashE:32.21,flashF:32.93,flashG:33.68,
  stopped:36.07,panic:34.91,go:37.55,exitBoard:38.3,miss:39.87,
  fork:42.54,ramp:43.41,shock:45.06,distance:afterExit(982),twelve:afterExit(987),
  mintExit:76.29,mintRamp:78.69,relief:78.64,shop:afterExit(1094),sign:afterExit(1098),
  later:92.18,regret:93.1,alone:95.35,truck:14.63,truckBack:14.87,sedan:16.7,compact:17.9,
}
export function cameraFor(set,s,name,u=.5){
  const v=s.van,k=s.kei
  if(name.startsWith('flash')){
    const id=name.at(-1),tall=id==='B'
    const x={A:-1,B:.68,C:-1,D:.65,E:-.63,F:.93,G:-.55}[id]
    return tall?local(id,[x,2.35,13.83],[0,1.75,5.1],42,{radius:14}):
      local(id,[x,1.54,8.07],[0,.85,1.95],41,{radius:11})
  }
  if(/^(mob|blink)/.test(name)){
    const i=Number(name.at(-1)),id='mob'+i
    const [x,y,z]=set.cars[id].getObjectByName('World').userData.eyes
    const close=name.startsWith('blink')
    return face(id,[x-.784,y+.058,z+.311],[x-.034,y-.047,z-.07],(close?35:49)-u*2)
  }
  switch(name){
    case 'opening':return shot([4.88,23,v.z-22],[3.43,.05,v.z+13],48,{radius:53})
    case 'tail':return bird(3.4,v.z+6,43,53)
    case 'mint':return local('kei',[-1.781,3.19,8.581],[-.11,.861,-.621],37,{radius:16})
    case 'minase':case 'relief':return face('kei',[.058,1.268,.59],[-.325,1.176,.094],53-u*3)
    case 'front':case 'panic':case 'shock':case 'regret':
      return face('van',[-.302,1.506,.999],[-.438,1.377,.239],(name==='front'?60:46)-u*3)
    case 'watch':case 'later':{
      const ref=set.watch.face
      const scale=(name==='watch'?1.24:1)-.076*u
      return shot(ref.localToWorld(V([.017,.031,.124*scale])).toArray(),
        ref.localToWorld(V([0,0,0])).toArray(),34,{dial:true,fill:.012,inner:true,radius:2})
    }
    case 'fly':return local('van',[-2.4,3.85,-10.25],[1.21,1.08,1.1],43,{radius:20})
    case 'window':return face('kei',[.589,1.263,.275],[-.381,1.182,.168],58)
    case 'brakes':return local('van',[-1.286,4.217,-11.877],[1.24,.99,1.02],40,{radius:23})
    case 'amber':case 'go':return local('van',[1.318,1.579,-7.84],[.22,1.01,-1.75],46,{radius:15})
    case 'plead':return face('van',[.536,1.398,.458],[-.437,1.369,.262],43-3*u)
    case 'creep':return bird(3.57,v.z,27.84,48)
    case 'leftMirror':return local('van',[-.07,1.45,.297],[1.047,1.177,1.057],43,{...tint,mirror:'left'})
    case 'roll':return shot([2.76,17.85,-41],[3.54,0,-22.5],59,{radius:29})
    case 'stop':return bird(2.59,-15.8,52,53)
    case 'approach':return local('A',[-.315,1.184,.326],[-.11,1.147,14],47,{feed:true,fill:.061,radius:32})
    case 'mirror':case 'mirrorOff':return local('van',[-.13,1.546,.187],[0,1.617,.669],56,{...tint,mirror:'center'})
    case 'cab':return local('B',[-.488,2.314,4.676],[0,1.29,20],47,{feed:true,fill:.063,radius:31})
    case 'warning':return local('kei',[-.173,1.271,.269],[-3.168,1.06,9.315],51,{feed:true,radius:32})
    case 'hazards':return local('G',[.471,2.245,-9.46],[0,1.06,-1.16],36,{radius:22})
    case 'stopped':return shot([1.71,37,-165],[2.82,0,-66],38,{radius:98})
    case 'exitBoard':return shot([1.9,2.5,-23+4*u],[6.52,6.84,0],39-4*u,{radius:20})
    case 'miss':return local('van',[-.316,1.544,.726],[5.33,6.25,9.13],73,{feed:true})
    case 'fork':return bird(4.97,16.92,56,49)
    case 'ramp':return shot([4.07,17,-3],[7.33,0,24.52],52,{radius:37})
    case 'distance':return shot([4.62,3.97,v.z],[10.55,5.33,1000],47,{radius:23})
    case 'twelve':return shot([7.5,6.47,v.z],[10.55,6.59,1000],42,{radius:16})
    case 'mintExit':return shot([4.28,15.5,-9.4],[6.39,.43,k.z],42,{radius:33})
    case 'mintRamp':return local('kei',[2.689,2.135,7.59],[.16,.869,-.63],35,{radius:18})
    case 'shop':return shot([3,2.53,v.z],[24,5.04,1102],65,{radius:39})
    case 'sign':return shot([3,3.38,v.z],[21.3,7.81,1100],39,{radius:28})
    case 'alone':return shot([3.83,5.52,afterZ(94.14)-12],[1.77,1.07,afterZ(95.51)],31,{radius:43})
    case 'truck':case 'sedan':case 'compact':{
      const id={truck:'mob3',sedan:'mob1',compact:'mob2'}[name]
      return local(id,[3.521,2.081,5.987],[0,.793,.294],52,{radius:11})
    }
    case 'truckBack':return local('mob3',[2.64,2.775,-4.911],[0,.831,-.086],55,{radius:10})
    case 'lorryBed':return local('mob3',[2.66,5.74,-3.352],[0,.824,0],41,{radius:12})
    default:throw Error('Unknown camera '+name)
  }
}
const afterZ=t=>-16+23*(t-36.55-4.6)

export async function studio(renderer,{quality=1856,...options}={}){
  const scene=new T.Scene(),camera=new T.PerspectiveCamera()
  const light=await daylight(scene,renderer,quality)
  const set=await createSet(options)
  const fill=new T.PointLight(0xffefdd,0,2.61)
  scene.add(set.root,fill)
  scene.fog=new T.FogExp2(0xcddfe9,.00395)
  renderer.toneMappingExposure=1.087
  function render(name,t,u=.5,override={}){
    const s=set.pose(t,override)
    const view=cameraFor(set,s,name,u)
    const {eye,at,fov,local,above,radius,dial,mirror,feed,inner}=view
    const world=p=>local?set.cars[local].localToWorld(V(p)):V(p)
    const target=world(at)
    camera.position.copy(world(eye))
    camera.up.set(0,above?0:1,above?1:0)
    if(dial)camera.up.set(0,1,0).transformDirection(set.watch.face.matrixWorld)
    camera.lookAt(target)
    const aspect=renderer.domElement.width/renderer.domElement.height
    Object.assign(camera,{fov:2*Math.atan(Math.tan(fov*Math.PI/360)*Math.max(1,(9/16)/aspect))*180/Math.PI,
      aspect,near:above?.6:dial?.001:inner?.012:feed?.06:.126,far:dial?12:inner&&!mirror?230:474})
    camera.updateProjectionMatrix()
    set.selectLOD(camera.position,{above})
    const focus=target.clone()
    if(mirror||feed)focus.z=s[local].z
    light.focus(focus.toArray(),radius??(inner?4.3:21))
    light.sun.position.copy(focus).addScaledVector(V([-.487,1.241,-.719]),49)
    fill.visible=!!view.fill
    fill.intensity=view.fill??0
    fill.position.copy(camera.position);fill.position.y+=dial?.05:.146
    const glass=new Map()
    if(local&&(feed||inner)){
      set.cars[local].traverse(o=>{
        const m=o.material
        if(!m?.transparent||!['Glass','Windshield','Window'].includes(m.name)||glass.has(m))return
        glass.set(m,m.opacity)
        m.opacity=feed?.054:.097
      })
    }
    try{
      if(mirror)set.mirrors.reflect(renderer,scene,local,[mirror])
      renderer.render(scene,camera)
    }finally{
      set.mirrors.reset()
      for(const [m,v] of glass)m.opacity=v
    }
    return s
  }
  return {set,camera,scene,renderer,light,render}
}

let view
export async function start({width,height,quality,mobs}){
  const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
  renderer.setSize(width,height,false)
  view=await studio(renderer,{quality,mobs})
  return Object.keys(stills)
}
export function draw([name,t=stills[name],u=.5]){
  view.render(name,t??stills[name],u)
  return view.renderer.domElement.toDataURL('image/jpeg',.964).split(',')[1]
}
export function active(){return view}
