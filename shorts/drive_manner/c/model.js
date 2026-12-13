// Units in metres, +Y up. Shared material and mesh tools.
import * as T from './three.module.js'
export {T}
export const pi=Math.PI, v=(...a)=>new T.Vector3(...a)
let seed=68361
export const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
export function group(parent,x=0,y=0,z=0){
 const g=new T.Group()
 parent.add(g); g.position.set(x,y,z);return g
}
const palette=new Map()
export function mat(color,opts){
 if(color.isMaterial)return color
 if(!opts&&palette.has(color))return palette.get(color)
 const m=new T.MeshPhongMaterial({color,specular:0x090909,...opts})
 if(!opts)palette.set(color,m)
 return m
}
export const probe=new T.WebGLCubeRenderTarget(512,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter})
export function enamel(color,power=.2,opts={}){
 const m=mat(color,{envMap:probe.texture,combine:T.AddOperation,reflectivity:power,specular:0x919191,shininess:116,...opts})
 m.onBeforeCompile=s=>{
  s.fragmentShader=s.fragmentShader.replace('#include <envmap_fragment>',T.ShaderChunk.envmap_fragment.replace('outgoingLight += envColor.xyz * specularStrength * reflectivity;',`
   float f=pow(1.0-abs(dot(normal,normalize(vViewPosition))),3.);
   outgoingLight+=envColor.xyz*(reflectivity+(1.-reflectivity)*f*.65);
  `))
 }
 return m
}
export function paint(w,h,fn){
 const c=document.createElement('canvas');c.width=w;c.height=h
 fn(c.getContext('2d'),w,h)
 const map=new T.CanvasTexture(c)
 map.colorSpace=T.SRGBColorSpace;map.anisotropy=4
 return map
}
export function mesh(g,geo,c,x=0,y=0,z=0){
 const m=new T.Mesh(geo,mat(c));g.add(m);m.position.set(x,y,z)
 m.castShadow=!m.material.transparent;m.receiveShadow=true
 return m
}
const unit=new T.BoxGeometry(), sphere=new T.SphereGeometry(1,20,14)
export function box(g,c,x,y,z,w,h,d,r=0){
 let geo=unit
 if(r){
  const N=4
  geo=new T.BoxGeometry(w,h,d,2*N+1,2*N+1,2*N+1)
  const p=geo.attributes.position,n=geo.attributes.normal
  const a=v(w,h,d).multiplyScalar(.5).addScalar(-r)
  for(let i=0;i<p.count;i++){
   const q=v().fromBufferAttribute(p,i)
   const delta=q.clone().divide(v(w,h,d)).multiplyScalar(2).multiplyScalar(1+1/(2*N))
   for(const k of ['x','y','z'])delta[k]=(delta[k]-Math.sign(delta[k])/(2*N))
   delta.normalize()
   for(const k of ['x','y','z'])q[k]=Math.sign(q[k])*a[k]+r*delta[k]
   p.setXYZ(i,...q);n.setXYZ(i,...delta)
  }
 }
 const b=mesh(g,geo,c,x,y,z)
 if(!r)b.scale.set(w,h,d)
 return b
}
export function oval(g,c,x,y,z,w,h,d){
 const m=mesh(g,sphere,c,x,y,z);m.scale.set(w,h,d);return m
}
export function rod(g,c,a,b,r,r2=r,n=12){
 const u=v(...a),d=v(...b).sub(u)
 const m=mesh(g,new T.CylinderGeometry(r2,r,d.length(),n),c,...u.addScaledVector(d,.5))
 m.quaternion.setFromUnitVectors(v(0,1,0),d.normalize())
 return m
}
export function line(g,c,pts,r,n=16,s=6){
 return mesh(g,new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(p=>v(...p))),n,r,s,false),c)
}
export function hoop(g,c,x,y,z,r,t,n=48){
 return mesh(g,new T.TorusGeometry(r,t,10,n),c,x,y,z)
}
export function grid(g,c,w,h,point,flip=false){
 const geo=new T.PlaneGeometry(1,1,w,h)
 const pos=geo.attributes.position
 for(let j=0;j<=h;j++)for(let i=0;i<=w;i++)
  pos.setXYZ(j*(w+1)+i,...point(i/w,j/h,i,j))
 // increasing u crossed with increasing v
 if(!flip){
  const index=geo.index.array
  for(let j=0;j<index.length;j+=3)[index[j],index[j+1]]=[index[j+1],index[j]]
 }
 geo.computeVertexNormals()
 return mesh(g,geo,c)
}
// Horizontal rings ordered bottom to top, with a superelliptic cross section.
export const sp=(x,p)=>Math.sign(x)*Math.abs(x)**p
export function loft(g,c,rows,p=1,n=48){
 return grid(g,c,n,rows.length-1,(u,t,i,j)=>{
  const [y,w,d,z=0,x=0]=rows[j],a=2*pi*u-pi
  return [x+w*sp(Math.sin(a),p),y,z+d*sp(Math.cos(a),p)]
 })
}
// Batch static opaque or transparent parts of a rigid assembly.
export function batch(g){
 const sets=new Map()
 g.updateWorldMatrix(true,true)
 const inv=g.matrixWorld.clone().invert()
 g.traverse(o=>{
  if(!o.isMesh)return
  const key=o.material.id+'-'+o.castShadow+'-'+o.receiveShadow
  if(!sets.has(key))sets.set(key,[])
  sets.get(key).push(o)
 })
 g.clear()
 for(const parts of sets.values()){
  const a=[],b=[],c=[],indices=[]
  for(const o of parts){
   const geo=o.geometry.clone().applyMatrix4(inv.clone().multiply(o.matrixWorld))
   const offset=a.length/3
   const {position,normal,uv}=geo.attributes
   for(let i=0;i<(geo.index?.count??position.count);i++)indices.push(offset+(geo.index?geo.index.getX(i):i))
   for(const [dest,source] of [[a,position],[b,normal],[c,uv]])for(const x of source.array)dest.push(x)
   geo.dispose()
  }
  const geo=new T.BufferGeometry()
  for(const [name,arr,n] of [['position',a,3],['normal',b,3],['uv',c,2]])geo.setAttribute(name,new T.Float32BufferAttribute(arr,n))
  geo.setIndex(indices)
  const o=mesh(g,geo,parts[0].material)
  o.castShadow=parts[0].castShadow;o.receiveShadow=parts[0].receiveShadow
 }
 return g
}
const ao=mat(0x14101e,{transparent:true,depthWrite:false,map:paint(256,256,ctx=>{
 const f=ctx.createRadialGradient(128,128,0,128,128,128)
 f.addColorStop(0,'#fff');f.addColorStop(.42,'#ffffffbc');f.addColorStop(1,'#ffffff00')
 ctx.fillStyle=f;ctx.fillRect(0,0,256,256)
})})
export function shadow(g,x,z,w,d,y=.009){
 const m=mesh(g,new T.PlaneGeometry(w,d),ao,x,y,z)
 m.rotation.x=-pi/2;m.receiveShadow=false
}
