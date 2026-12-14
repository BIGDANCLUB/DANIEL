// Staging for camera checks only. Coordinates use the figure sheet's scale.
import * as T from 'three'
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
const unit=1.68/1006, vec=(...a)=>new T.Vector3(...a), tau=Math.PI*2
const basic=(color,extra)=>new T.MeshBasicMaterial({color,side:T.DoubleSide,...extra})
function add(g,geometry,mat,p=[0,0,0]){
  const m=new T.Mesh(geometry,mat.isMaterial?mat:basic(mat))
  m.position.set(...p);g.add(m);return m
}
function box(g,p,d,c,r=0){
  return add(g,r?new RoundedBoxGeometry(...d,3,r):new T.BoxGeometry(...d),c,p)
}
function oval(g,p,d,c){
  const m=add(g,new T.SphereGeometry(1,48,28),c,p)
  m.scale.set(...d)
  return m
}
function curve(g,points,r,c,closed=false,n=52){
  const path=new T.CatmullRomCurve3(points.map(a=>vec(...a)),closed)
  return add(g,new T.TubeGeometry(path,n,r,10,closed),c)
}
function sheet(g,n,m,fn,c){
  const vertices=[],indices=[]
  for(let j=0;j<=m;j++)for(let i=0;i<=n;i++){
    const k=vertices.length/3
    vertices.push(...fn(i/n,j/m))
    if(j<m&&i<n)indices.push(k,k+1,k+n+1,k+1,k+n+2,k+n+1)
  }
  const geom=new T.BufferGeometry()
  geom.setAttribute('position',new T.Float32BufferAttribute(vertices,3))
  geom.setIndex(indices)
  geom.computeVertexNormals()
  return add(g,geom,c)
}
function group(g,p=[0,0,0]){
  const o=new T.Group();o.position.set(...p);g.add(o);return o
}
function wheel(g){
  const w=group(g,[0,259,248]);w.name="wheel"
  w.rotation.x=Math.PI-Math.atan(.358)
  const rim=add(w,new T.TorusGeometry(103,9.35,32,160),0x2d3241)
  rim.name='Leather'
  for(const [R,z,r,c] of [[97,6.8,1.07,0x626a75],[98,-7.7,.78,0x1d222d],[111.8,1.1,.94,0x414855]]){
    add(w,new T.TorusGeometry(R,r,7,150),c,[0,0,z])
  }
  for(const angle of [1.13,2.02,4.15,5.27]){
    const ring=add(w,new T.TorusGeometry(9.37,.93,7,38),0x171e2e,[103*Math.cos(angle),103*Math.sin(angle),0])
    ring.rotation.z=angle;ring.rotateX(Math.PI/2)
  }
  for(const s of [-1,1]){
    box(w,[61*s,-17,-7],[79,20,10],0x252b38,4).rotation.z=s*.115
    box(w,[64*s,-24,-.8],[68,3,3],0xb5bec7,1.4).rotation.z=s*.107
    box(w,[61*s,-14,-.6],[24,11,5],0x454e60,2.6).rotation.z=s*.125
    for(let i=0;i<3;i++)box(w,[s*(54+i*7),-14.5+i*.73,2.1],[5,5,.9],0x181f2c,1)
    box(w,[s*20,-61,-6],[11,78,9],0x27313e,4).rotation.z=-s*.283
    box(w,[s*21,-62,-1.3],[2.4,74,1.6],0x9aabb5,1.4).rotation.z=-s*.283
  }
  oval(w,[0,0,-8],[52,42,16],0x171e2c)
  oval(w,[0,0,-4],[50,40,15],0x3d4657)
  curve(w,[[-44,-8,1],[-34,-23,5],[0,-37,4],[34,-23,5],[44,-8,1]],.98,0x737c86)
  box(w,[0,0,-59],[48,47,101],0x252d37,12)
}
function chair(parent){
  const g=group(parent);g.name="seat"
  const mat=0x485561,mid=0x566473,trim=0x2b3b4a,welt=0xa5b5b6
  box(g,[0,523,75],[273,68,287],trim,26)
  box(g,[0,513,75],[266,48,283],mat,20)
  box(g,[0,524,56],[230,63,221],0x253646,18)
  box(g,[0,592,41],[184,119,163],0x1f2a39,15)
  for(const s of [-1,1]){
    box(g,[s*122,510,61],[39,43,255],mid,19)
    curve(g,[[s*141,506,-48],[s*141,506,92],[s*138,504,177],[s*126,500,190]],1.03,welt)
    box(g,[s*104,583,38],[16,45,235],0x404a56,5)
    box(g,[s*118,589,52],[5,11,187],0x717a80,2)
  }
  // Hinges and guides are behind the side bolsters.
  box(g,[0,534,-55],[262,61,119],trim,22)
  for(const s of [-1,1]){
    box(g,[s*118,500,-88],[35,91,122],0x233041,16).rotation.x=-.27
    for(const [x,r,c] of [[134,35,0x1d2833],[136,30,0x687680],[138,26,0x374653],[139,17,0x515f69]]){
      oval(g,[s*x,492,-107],[5,r,r],c)
    }
    box(g,[s*138,534,110],[8,12,52],0x263341,5)
    box(g,[s*142,532,110],[4,9,41],0x697882,2)
    box(g,[s*140,533,66],[7,15,18],0x202833,4)
  }
  box(g,[-145,150,-147],[51,46,37],0x28303b,12)
  box(g,[-168,150,-141],[8,31,29],0x65727c,4)
  const b=group(g,[0,472,-134])
  b.rotation.x=.111
  box(b,[0,-147,-10],[277,380,64],trim,29)
  box(b,[0,-157,-4],[267,358,61],mat,25)
  for(const s of [-1,1]){
    box(b,[s*111,-147,20],[52,330,54],0x596a75,24)
    curve(b,[[s*136,1,19],[s*137,-49,18],[s*137,-204,18],[s*135,-275,16],[s*121,-304,17]],.91,welt)
    box(b,[s*42,-358,-10],[8,82,8],0xb3bdc1,3.2)
  }
  for(let i=0;i<4;i++){
    box(b,[0,-290+i*68,25],[188,4,3],0x344150,1)
    box(b,[0,-286+i*68,25],[188,2,3],0x7c8992,1)
  }
  box(b,[0,-401,-11],[204,114,76],trim,33)
  box(b,[0,-399,-5],[199,108,72],mid,32)
  curve(b,[[-99,-388,6],[-97,-431,4],[-84,-448,7],[0,-455,11],[83,-448,7],[98,-431,4],[99,-388,6]],1,welt)
}
export function makeStage(kind){
  const g=new T.Group()
  g.scale.set(unit,-unit,unit)
  g.position.y=unit*1014.7375
  if(['drive','window','grip'].includes(kind)){
    if(kind!=='grip')chair(g)
    wheel(g)
    if(kind!=='grip')belt(g)
    if(kind==='window')cab(g)
  }
  if(kind==='cafe')dessert(g)
  return g
}
function belt(g){
  const anchor=group(g);anchor.name='beltStrap'
  const track=new T.CatmullRomCurve3([
    [-170,149,-135],[-122,165,-71],[-81,178,-22],[-60,187,3],[-50,198,24],[-42,212,44],
    [-29,235,68],[-13,257,88],[4,274,95],[24,298,92],[43,322,73],[67,349,53],[97,385,52],
    [111,411,55],[126,443,59]
  ].map(p=>vec(...p)),false)
  function at(v,u){
    const c=track.getPoint(v),d=track.getTangent(v),normal=vec(0,-Math.max(0,1-v*2),Math.min(1,v*3)).normalize()
    const axis=d.clone().cross(normal).normalize()
    return c.addScaledVector(axis,u).toArray()
  }
  sheet(anchor,4,64,(u,v)=>at(v,23*(u-.5)),0x282d38)
  for(let s of [-1,1]){
    const points=Array.from({length:65},(_,i)=>at(i/64,10.1*s))
    curve(anchor,points,.52,0x5b6069,false,78)
  }
  box(g,[127,449,60],[27,37,26],0x272d34,5).rotation.z=-.39
  box(g,[128,431,62],[14,7,17],0x9a4438,1).rotation.z=-.39
}
function cab(g){
  const dark=0x202b37,satin=0x53616e,deep=0x111924,body=0x93d2bf,lit=0xc6f1df
  // The opposite window, far door trim and dashboard.
  box(g,[545,453,102],[110,282,935],dark,24)
  box(g,[499,333,118],[30,44,642],satin,8)
  box(g,[499,313,118],[40,14,642],deep,5)
  box(g,[528,133,-188],[82,464,118],0x414a54,25)
  box(g,[535,158,289],[57,485,74],dark,16).rotation.x=.59
  box(g,[159,141,-267],[732,696,121],deep,39)
  box(g,[159,-89,36],[758,87,602],0x404a54,32)
  box(g,[143,416,447],[740,294,235],dark,48)
  box(g,[167,308,411],[735,95,163],0x404c58,42)
  box(g,[167,332,353],[741,12,49],0x899597,5)
  oval(g,[0,293,379],[154,66,70],0x2c3844)
  oval(g,[0,299,369],[142,54,65],deep)
  box(g,[0,299,312],[153,59,19],0x353e45,7)
  box(g,[-143,291,372],[57,83,68],dark,17).rotation.y=.48
  for(let i=0;i<5;i++)box(g,[-172,269+i*11,367],[4,4,42],satin,1.9)
  curve(g,[[-91,300,327],[-112,300,294],[-132,293,284]],5.6,deep)
  // A white roof, a mint door with a gently rising beltline and rubber lips.
  const side=group(g,[-198,0,0])
  for(const [x,h,c] of [[-4,87,deep],[1,78,dark],[-18,63,0x384754],[-25,49,0xf7f9ed]]){
    box(side,[x,-58,-3],[48,h,524],c,Math.min(23,h*.43))
  }
  for(const [x,z,r,c] of [[0,-165,119,deep],[-15,-166,99,dark],[-31,-172,84,0x42535b],[-36,-194,55,lit]]){
    box(side,[x,137,z],[43,483,r],c,19)
  }
  for(const [x,z,r,c] of [[0,341,91,deep],[-4,349,71,satin],[-17,355,64,body],[-30,372,21,lit]]){
    box(side,[x,130,z],[48,460,r],c,17).rotation.x=.54
  }
  box(side,[-43,-81,-38],[62,76,627],0xe7eee4,25)
  box(side,[-51,-63,-38],[58,44,606],0xfffef2,18)
  const sill=group(side,[0,377,100]);sill.rotation.x=-.035
  box(sill,[-3,62,0],[109,259,865],deep,30)
  box(sill,[-27,97,0],[86,306,828],body,27)
  box(sill,[-49,-54,0],[22,24,748],0x435351,11)
  box(sill,[-54,-43,0],[24,9,729],0xe2f1ed,4)
  box(sill,[-66,-20,0],[9,16,766],lit,3)
  box(sill,[-69,-10,0],[6,5,766],0x80b9ac,2)
  box(sill,[-72,92,0],[9,119,790],0x7dbcae,4)
  curve(sill,[[-73,-15,-149],[-72,56,-156],[-72,197,-150]],1.63,0x557677)
  box(sill,[-79,14,-73],[17,19,104],0x66988e,8.5)
  box(sill,[-87,9,-71],[17,15,95],lit,7.3)
  box(side,[-42,297,384],[78,47,105],deep,21)
  box(side,[-110,286,371],[131,58,65],dark,29)
  oval(side,[-182,273,361],[95,59,68],deep)
  oval(side,[-184,266,367],[96,55,71],body)
  oval(side,[-191,257,367],[87,46,69],lit)
  oval(side,[-193,253,375],[68,39,62],0xd8f8df)
  // Very light reflections leave the eyes and the mouth legible.
  sheet(side,1,1,(u,v)=>[-13,322*v-12,-129+500*u],basic(0xb8e2fb,{transparent:true,opacity:.061,depthWrite:false}))
  for(const [z,w,o] of [[-46,55,.075],[-68,14,.13],[271,70,.093],[314,12,.13]]){
    sheet(side,1,1,(u,v)=>[-20,332*v-12,z-v*151+u*w],basic(0xf9ffff,{transparent:true,opacity:o,depthWrite:false}))
  }
}
// Vertex colours give specular shapes without requiring an HDR environment.
function tint(obj, shade){
  const g=obj.geometry, a=g.getAttribute('position'),values=[]
  for(let i=0;i<a.count;i++){
    const c=new T.Color(shade(a.getX(i),a.getY(i),a.getZ(i),i))
    values.push(c.r,c.g,c.b)
  }
  g.setAttribute('color',new T.Float32BufferAttribute(values,3))
  obj.material.vertexColors=true
  return obj
}
const mix=(a,b,k)=>new T.Color(a).lerp(new T.Color(b),Math.max(0,Math.min(1,k)))
function inkOval(g,p,r,lo,hi){
  return tint(oval(g,p,r,0xffffff),(x,y,z)=>mix(lo,hi,.5-.5*y-.24*x+.17*z))
}
function dessert(g){
  const furniture=group(g);furniture.name='table'
  box(furniture,[0,370,387],[884,9,520],0x996649,4)
  for(let i=0;i<12;i++){
    box(furniture,[0,366.4,149+43*i],[878,3.5,42.39],i%2?0xc48e5d:0xc68f60,1)
    for(let k=0;k<5;k++){
      const z=135+i*43+k*6+Math.sin(2*k+i)*3
      curve(furniture,[[-400,364.61,z+3],[-113,364.55,z],[-30,364.58,z+1],[245,364.55,z-2],[395,364.58,z+4]],.19,k%2?0xd59c68:0xb07a4d,false,13)
    }
  }
  const plate=group(g,[17,355,248]);plate.name='dish'
  oval(plate,[2,9,0],[66,1,66],0x946040)
  inkOval(plate,[0,.65,0],[64,8.5,64],0x987966,0xe3ddd8)
  oval(plate,[0,-2.4,0],[64.6,4.3,64.6],0xfff7e6)
  for(const [r,y,c] of [[62,-3.7,0x986436],[60.2,-4.1,0xe4bc75],[54,-4.6,0xebe4d5],[44,-3.7,0xfdf1d8]]){
    const m=add(plate,new T.TorusGeometry(r,.85,8,64),c,[0,y,0])
    m.rotation.x=Math.PI/2
  }
  oval(plate,[0,-5,0],[42,2.8,42],0x914312)
  oval(plate,[0,-5.8,0],[40.6,2.59,40.6],0xd36a1f)
  const custard=group(plate,[0,-7,0])
  const creamColor=0xffdf8a
  tint(sheet(custard,96,24,(u,v)=>{
    const r=32.2-v*7.4+Math.sin(Math.PI*v)*.76-.56*Math.cos(6.28*v)
    return [r*Math.sin(u*tau),-v*38,r*Math.cos(u*tau)]
  },0xffffff),(x,y,z)=>mix(mix(0xcf641f,creamColor,.8-x/49+z/90),0x935322,Math.pow(-y/38,9)*.71))
  tint(sheet(custard,88,7,(u,v)=>{
    const a=u*tau,r=25.66-v*1.54
    return [r*Math.sin(a),-34-v*5.4+(1-v)*(Math.sin(u*53)+5*Math.pow(Math.max(0,Math.sin(a*5)),13)),r*Math.cos(a)]
  },0xffffff),(x,y,z)=>mix(0x7e280a,0xcf5919,.35-x/48+z/150))
  inkOval(custard,[0,-38.3,0],[24.74,2.4,24.74],0x73210a,0xc75b1e)
  oval(custard,[-15,-38.87,14],[4,.61,3.1],0xffe28d)
  curve(custard,[[-17,-26,22],[-16.9,-22,22.8],[-17.4,-14,23.38]],1.78,0xfff1a8)
  curve(custard,[[-16,-26,22.8],[-15.6,-20,23.8],[-16.6,-15,23.9]],.67,0xfffae1)
  for(let i=0;i<12;i++){
    const a=i*tau/12
    inkOval(custard,[9*Math.sin(a),-43.3,9*Math.cos(a)],[6.1,6.5,6.2],0xe2b67e,0xfffbe2)
    inkOval(custard,[6.3*Math.sin(a+.31),-48,6.3*Math.cos(a+.31)],[5.3,5.24,5.25],0xe9c294,0xfffee9)
  }
  inkOval(custard,[0,-55.4,0],[9.8,9.7,9.8],0x840d22,0xfb2f34)
  oval(custard,[-3.7,-59.8,7.92],[2.25,1.66,1.2],0xffede2)
  oval(custard,[-.3,-61.1,7.52],[.99,.76,.89],0xffccc4)
  curve(custard,[[0,-64,0],[2,-72,0],[8,-79,0],[15,-83,0]],.93,0x785025)
  // The wrist and the spoon share a common translation curve in the take.
  const spoon=group(g);spoon.name='spoon'
  const line=[[-99,273,218],[-82,287,219],[-65,298.6,218],[-47,308.8,222],[-31,317,230],[-20,323,235]]
  curve(spoon,line,1.62,0x687583)
  curve(spoon,line.map(([x,y,z])=>[x,y-1,z+.9]),.92,0xfffaf1)
  inkOval(spoon,[-98,274,218],[6.7,2.6,3],0x86858c,0xfffbdc).rotation.z=.62
  inkOval(spoon,[-18,323.8,236],[12.6,4.11,8.24],0x646071,0xf3faf6).rotation.z=.14
  oval(spoon,[-18,322.9,236],[12.7,1.8,8.61],0xe2eff9).rotation.z=.15
  inkOval(spoon,[-18,322.2,236],[10.7,1.68,7.4],0xffedcf,0x827b70).rotation.z=.14
  g.userData.update=t=>{
    const scoop=T.MathUtils.smoothstep(t,.06,.99),rise=T.MathUtils.smoothstep(t,1.25,2)
    spoon.position.set(-14*(1-scoop),-5*(1-scoop)-28*rise,-12*(1-scoop)-7*rise)
    const f=Math.max(0,t-.79),wobble=Math.sin(f*18)*Math.exp(-f*2.24)
    custard.rotation.z=.085*wobble
    custard.rotation.x=.035*wobble
    custard.scale.y=1-.049*Math.sin(28*f)*Math.exp(-f*2.7)
  }
}
