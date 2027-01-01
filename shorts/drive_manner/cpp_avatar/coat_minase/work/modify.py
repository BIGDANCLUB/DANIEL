p='look.mjs'
s=open(p).read().replace('import { minase }',"import { fitBelt } from '../fitted_belt.mjs'\nimport { minase }")
s=s[:s.index(' const swing=')]+''' // In the hips frame, reach over the leading knee while keeping the back loose.
 actor.updateWorldMatrix(true,true)
 const knees=['left','right'].map(side=>bone('hips').worldToLocal(bone(side+'LowerLeg').getWorldPosition(new T.Vector3())).z)
 for(const {p,rest} of hems){
 for(let i=0;i<p.count;i++){
 const y=rest[i*3+1],z=rest[i*3+2],x=rest[i*3]
 const front=z>.012
 const advance=front?Math.max(0,...knees):Math.min(0,...knees)
 const amount=T.MathUtils.smoothstep(.97-y,0,.39)
 const weight=T.MathUtils.smoothstep(Math.abs(z-.012),0,.09)
 p.setZ(i,z+advance*.87*amount*weight)
 }
 p.needsUpdate=true
 }
'''+s[s.index(' em.resetValues()'):]
s=s.replace(' winter(d.S)',''' winter(d.S)
 const W=car.getObjectByName('World'),web=d.group.children[1]
 // Fit only the upright part. The folded lap is farther forward than the buckle.
 const pieces=[]
 d.S.traverse(o=>{
 if(!o.isSkinnedMesh||o.userData.line||!o.name.startsWith('Bodice'))return
 const g=o.geometry
 if(!o.morphTargetDictionary?.seatDrape && o.morphTargetDictionary?.seatDrape!==0){pieces.push(o);return}
 const index=g.index.array,subset=[]
 for(let i=0;i<index.length;i+=3)if(g.attributes.position.getY(index[i])>1.046)subset.push(index[i],index[i+1],index[i+2])
 const item=Object.create(o)
 item.geometry=Object.create(g)
 item.geometry.setIndex(subset)
 pieces.push(item)
 })
 web.children.push(...web.children.splice(0,3))
 fitBelt(W,{traverse:fn=>pieces.forEach(fn)},W.userData.driver_hip,web)
 const strip=web.children[3],pos=strip.geometry.attributes.position
 console.log('belt',JSON.stringify(Array.from({length:19},(_,i)=>new T.Vector3().fromBufferAttribute(pos,i*35+3).multiplyScalar(1000).toArray().map(Math.round))))''')
open(p,'w').write(s)
