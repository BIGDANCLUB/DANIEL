/* The GLB writer always splits a quad 012 / 023. A short list marks real triangles. */
import * as T from 'three'
export function showQuads(root){
 let quads=0,triangles=0
 root.traverse(o=>{
  if(!o.isMesh)return
  if(o.userData.line){o.visible=false;return}
  const g=o.geometry.toNonIndexed(),n=g.attributes.position.count/3
  const lone=new Set(o.userData.singleTriangles),bary=new Float32Array(n*9)
  for(let i=0;i<n;i++){
   const single=lone.has(i)
   if(single)triangles++;else quads++
   for(let j=0;j<(single?1:2);j++){
    const k=9*(i+j)
    for(let v=0;v<3;v++){
     bary[k+v*3+v]=1
     // The edge opposite corner 1 (first tri) / corner 2 (second tri) is internal.
     if(!single)bary[k+v*3+1+j]=1
    }
   }
   if(!single)i++
  }
  g.setAttribute('edgeCoord',new T.BufferAttribute(bary,3))
  const m=new T.MeshStandardMaterial({color:0xb6ceef,roughness:.87,side:T.DoubleSide})
  m.onBeforeCompile=s=>{
   s.vertexShader='attribute vec3 edgeCoord;varying vec3 ec;\n'+s.vertexShader
   s.vertexShader=s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nec=edgeCoord;')
   s.fragmentShader='varying vec3 ec;\n'+s.fragmentShader
   s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
     vec3 distancePx=ec/max(fwidth(ec),vec3(1e-7));
     float mask=smoothstep(.30,1.27,min(distancePx.x,min(distancePx.y,distancePx.z)));
     outgoingLight=mix(vec3(.012,.039,.11),outgoingLight,mask);
     #include <opaque_fragment>`)
  }
  o.geometry=g;o.material=m
  o.castShadow=false;o.receiveShadow=false
 })
 console.log('quad edges',quads,'triangle faces',triangles)
}
