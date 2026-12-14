// Staging for camera checks only. Coordinates use the figure sheet's scale.
import * as T from 'three'
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js'
const unit=1.72/1218, vec=(...a)=>new T.Vector3(...a), tau=Math.PI*2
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
// The origin is the foot of the dish. The radial cross section matches
// the wrist targets in acting.h and the hand clearance check.
export function makeDish(){
  const plate=new T.Group()
  plate.scale.set(unit,-unit,unit)
  const porcelain=(a,r,y)=>[r*Math.sin(a*tau),y,r*Math.cos(a*tau)]
  const rim=r=>{
    const t=Math.min(1,Math.max(0,(r-41)/39))
    return -7.5-17.8*t*t*(2-t)
  }
  for(const s of [-1,1]){
    const m=sheet(plate,100,28,(u,v)=>porcelain(u,80*v,rim(80*v)+s*2.36),0xffffff)
    tint(m,(x,y,z)=>s>0?mix(0x98745f,0xe9dbcd,.48-.48*y/26-x/172):mix(0xfff5db,0xfffcf2,.48-x/137))
  }
  sheet(plate,100,4,(u,v)=>porcelain(u,80.1,-23.-4.6*v),0xfaf0dc)
  for(const [r,y,c,d] of [[80,-25.3,0xa8733b,1.03],[77.6,rim(77.6)-2.49,0xe1b95e,.91],[70,rim(70)-2.44,0xc0934e,.61],[33,-3.1,0xd8c4b4,3.1]]){
    const m=add(plate,new T.TorusGeometry(r,d,12,96),c,[0,y,0]);m.rotation.x=Math.PI/2
  }
  const dessert=group(plate,[0,-4.2,0]);dessert.scale.setScalar(1.146)
  oval(dessert,[0,-5,0],[42,2.8,42],0x914312)
  oval(dessert,[0,-5.8,0],[40.6,2.59,40.6],0xd36a1f)
  const custard=group(dessert,[0,-7,0])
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
  return plate
}
export function makeTable(){
  const g=new T.Group(),furniture=group(g)
  g.scale.set(unit,-unit,unit)
  g.position.y=(1234-695)*unit
  g.name='CafeTable'
  box(furniture,[0,18,455],[956,31,562],0x926242,5)
  for(let i=0;i<11;i++){
    let z=200+i*51
    box(furniture,[0,2,z],[954,4,50.7],i%2?0xc28c5c:0xc58f5f,2)
    for(let k=0;k<6;k++){
      const q=z-21+k*7+Math.sin(2*k+i)*2.4
      curve(furniture,[[-476,.02,q+3],[-113,.04,q],[-30,.02,q+1],[245,.02,q-2],[476,.02,q+4]],.21,k%2?0xce9866:0xae7750,false,13)
    }
  }
  for(const s of [-1,1])for(const z of [206,703])box(furniture,[424*s,280,z],[36,525,43],0x855135,4)
  const shadow=oval(furniture,[2,-.16,279],[83,.45,84],basic(0x573320,{transparent:true,opacity:.52,depthWrite:false}))
  g.updateShadow=h=>{
    const v=Math.max(0,Math.min(1,(h-.761)/.34))
    shadow.material.opacity=.53-.47*v
    shadow.scale.set(83-20*v,.45,84-20*v)
  }
  return g
}
