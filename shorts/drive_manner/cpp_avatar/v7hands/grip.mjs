import * as T from 'three'
const V=(...a)=>new T.Vector3(...a)
export function wheelGoal(side,spec){
 const s=side==='right'?-1:1
 const a=57.39*Math.PI/180,axis=V(...spec.steering_axis)
 const R=V(s*Math.cos(a),Math.sin(a)*axis.z,-Math.sin(a)*axis.y)
 const Z=V(-s*Math.sin(a),Math.cos(a)*axis.z,-Math.cos(a)*axis.y)
 // The wheel is a torus in (axis, radial, tangent) coordinates.
 // Tilt the palm so each pad reaches the rim despite unequal finger lengths.
 const local=(x,y,z)=>axis.clone().multiplyScalar(x).addScaledVector(R,y).addScaledVector(Z,z)
 const f=local(.95599,.2919706,.0289181),up=local(-.2922755,.9563096,.0068539)
 const d=V(...spec.steering_center).sub(V(...spec.driver_hip)).addScaledVector(R,spec.steering_radius)
   .addScaledVector(up,.02484).addScaledVector(f,-.05723)
 return [d.toArray(),[s,-1,-.2],f.toArray(),local(-.0256535,-.0150043,.9995583).toArray()]
}
export function probe(st){
 const {H,spec,b,driver,car,renderer,capture}=st
 const center=V(...spec.steering_center),axis=V(...spec.steering_axis)
 const cv=document.createElement('canvas')
 cv.width=1440;cv.height=720
 const ctx=cv.getContext('2d')
 st.portrait('wheel')
 const wheel=car.getObjectByName('SteeringWheel')
 const visible=[]
 wheel.traverse(o=>{if(o.isMesh)visible.push(o)})
 st.setBare(true)
 for(const o of visible)o.layers.set(0)
 renderer.setSize(360,360,false)
 for(const [i,side] of ['right','left'].entries()){
  const wrist=b(side+'Hand'),s=i?1:-1,wp=wrist.getWorldPosition(V())
  console.log('wheel',side,'IK distance mm',wp.distanceTo(H.clone().add(V(...wheelGoal(side,spec)[0])))*1e3)
  const aim=wp.clone().sub(center)
  aim.addScaledVector(axis,-aim.dot(axis)).normalize().multiplyScalar(spec.steering_radius).add(center)
  for(const [k,dir] of [[0,0,1],[s,.55,.45],[-s,-.22,-.55],[-s,.65,.14]].entries()){
   const cam=new T.OrthographicCamera(-.09,.09,.09,-.09,.04,.47)
   cam.position.copy(aim).addScaledVector(V(...dir).normalize(),.26)
   cam.lookAt(aim)
   ctx.drawImage(capture(cam),k*360,i*360)
  }
  driver.S.traverse(o=>{
   if(!o.isSkinnedMesh||!o.name.endsWith('_2')||!o.name.includes('arms'))return
   const g=o.geometry.attributes
   const gaps=Array.from({length:6},()=>[])
   for(let k=0;k<g.position.count;k++){
    if(g.position.getX(k)*s<.558)continue
    const p=o.getVertexPosition(k,V()).applyMatrix4(o.matrixWorld).sub(center)
    const x=p.dot(axis)
    const r=p.addScaledVector(axis,-x).length()-spec.steering_radius
    const d=(Math.hypot(r,x)-.0168)*1000
    const digit=Math.max(0,Math.floor((g.skinIndex.getX(k)-(i?10:34))/3)+1)
    gaps[digit]?.push(d)
   }
   console.log('palm, index, middle, ring, little, thumb mm',JSON.stringify(gaps.map(ds=>[+Math.min(...ds).toFixed(1),ds.filter(d=>d<0).length,ds.filter(d=>d<2).length])))
  })
 }
 for(const o of visible)o.layers.set(0)
 st.setBare(false)
 return cv.toDataURL('image/jpeg',.96)
}
