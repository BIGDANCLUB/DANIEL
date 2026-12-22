// Collision checks operate on actual VRM triangles after the runtime has
// applied morph targets, bone matrices, scene placement and prop transforms.
// Outlines are duplicate inverted hulls. They are never physical surfaces.
import * as T from 'three'
const pt=()=>new T.Vector3()
const S=1.68/1006
function visit(root,inverse,allow,callback){
  root.updateWorldMatrix(true,true)
  root.traverse(o=>{
    if(!o.isSkinnedMesh||/Contour|outline|linework/i.test(o.material.name))return
    const id=parseInt(o.name)||parseInt(o.parent.name)
    if(!allow(id))return
    const p=o.geometry.attributes.position
    const m=inverse.clone().multiply(o.matrixWorld)
    const a=new Array(p.count)
    for(let i=0;i<p.count;i++)a[i]=o.getVertexPosition(i,pt()).applyMatrix4(m)
    callback(id,o,a,o.geometry.index.array)
  })
}
function empty(){return {tested:0,crossings:0,min:[Infinity,Infinity,Infinity],max:[-Infinity,-Infinity,-Infinity]}}
function add(r,v){
  r.crossings++
  const a=v.toArray()
  for(let i=0;i<3;i++){r.min[i]=Math.min(r.min[i],a[i]);r.max[i]=Math.max(r.max[i],a[i])}
}
function clean(r){
  if(!r.crossings){delete r.min;delete r.max}
  else for(const k of ['min','max'])r[k]=r[k].map(x=>+x.toFixed(6))
  return r
}
const inverse=object=>{
  object.updateWorldMatrix(true,false)
  return object.matrixWorld.clone().invert()
}
const handTriangle=(attr,i)=>(Math.abs(attr.getX(i))>.537)
export function phoneCheck(root,phone){
  const result=empty(),range=[.0395,.079,.0065],details=[]
  // Clip triangles to the conservative closed box. Rounded corners can only
  // increase clearance. This also detects a crossing with all vertices outside.
  visit(root,inverse(phone),id=>id===8,(id,o,p,index)=>{
    const attr=o.geometry.attributes.position
    for(let i=0;i<index.length;i+=3){
      const a=index[i],b=index[i+1],c=index[i+2]
      if(attr.getX(a)<.523)continue
      result.tested++
      let poly=[p[a],p[b],p[c]]
      for(let j=0;j<3;j++)for(const sign of [-1,1]){
        if(!poly.length)break
        let list=[]
        for(let k=0;k<poly.length;k++){
          const u=poly[k],v=poly[(k+1)%poly.length]
          const radius=j===2?(sign===1?.0066:.0085):range[j]
          let d=sign*u.getComponent(j)-radius,e=sign*v.getComponent(j)-radius
          if(d<0)list.push(u)
          if(d<0!==e<0)list.push(u.clone().lerp(v,d/(d-e)))
        }
        poly=list
      }
      if(poly.length){
        add(result,poly[0])
        if(details.length<12)details.push([a,b,c].map(n=>[attr.getX(n)/S-334.02,788.7375-attr.getY(n)/S,attr.getZ(n)/S+10,...p[n].toArray().map(x=>x*1e3)].map(x=>+x.toFixed(2))))
      }
    }
  })
  return {...clean(result),details}
}
export function wheelCheck(root,wheel){
  const result=empty(),group={}
  let closest=Infinity
  const distance=p=>Math.hypot(Math.hypot(p.x,p.y)-103*S,p.z)-9.35*S
  visit(root,inverse(wheel),id=>id===8,(id,o,p,index)=>{
    const a=o.geometry.attributes
    const mid=pt(),mean=pt()
    for(let i=0;i<index.length;i+=3){
      if(!handTriangle(a.position,index[i]))continue
      result.tested++
      const v=[p[index[i]],p[index[i+1]],p[index[i+2]]]
      let best=distance(mean.copy(v[0]).add(v[1]).add(v[2]).multiplyScalar(1/3))
      for(let j=0;j<3;j++)best=Math.min(best,distance(v[j]),distance(mid.lerpVectors(v[j],v[(j+1)%3],.5)))
      closest=Math.min(closest,best)
      let bone=o.skeleton.bones[a.skinIndex.getX(index[i])].name
      const row=group[bone]??={count:0,mm:1e3}
      if(best<0){
        add(result,mean)
        row.count++
      }
      if(best*1000<row.mm){
        row.mm=+(best*1000).toFixed(4)
        const n=index[i],at=a.position
        row.source=[Math.abs(at.getX(n))/S-334.02,788.7375-at.getY(n)/S,at.getZ(n)/S+10].map(x=>+x.toFixed(2))
      }
    }
  })
  return {...clean(result),group,closestMM:+(closest*1e3).toFixed(5)}
}
// Triangle against triangle. The webbing is a thin, two-sided ruled surface.
// Test edges from both faces after rejecting disjoint AABBs.
const ray=new T.Ray(),hit=pt()
function crossing(a,b,c,u,v,w){
  const one=(a,b)=>{
    ray.origin.copy(a)
    ray.direction.subVectors(b,a)
    if(!ray.intersectTriangle(u,v,w,false,hit))return false
    return hit.distanceToSquared(a)<=ray.direction.lengthSq()
  }
  return one(a,b)||one(b,c)||one(c,a)
}
function bands(group,edges){
  const strips=[]
  for(const i of (edges?[0,1,2,3,4,5]:[0,3])){
    const mesh=group.children[i]
    const rows=[],pos=mesh.geometry.attributes.position,idx=mesh.geometry.index.array
    const all=new T.Box3()
    const p=Array.from({length:pos.count},(_,j)=>pt().fromBufferAttribute(pos,j).applyMatrix4(mesh.matrix))
    for(let j=0;j<idx.length;j+=3){
      const v=[p[idx[j]],p[idx[j+1]],p[idx[j+2]]]
      const box=new T.Box3().setFromPoints(v)
      all.union(box)
      rows.push({v,box})
    }
    strips.push({id:(i<3?'shoulder':'lap')+(i%3?'Edge'+i%3:''),rows,all})
  }
  return strips
}
export function belts(root,belt,edges=true,trace=false){
  belt.updateWorldMatrix(true,true)
  const strips=bands(belt,edges),box=new T.Box3()
  const result={tested:0,crossings:0,edges:0,regions:{}}
  visit(root,inverse(belt),id=>true,(id,o,p,idx)=>{
    const outer=new T.Box3().setFromPoints(p)
    const active=strips.filter(s=>s.all.intersectsBox(outer))
    if(!active.length)return
    result.tested+=idx.length/3
    for(let i=0;i<idx.length;i+=3){
      const a=p[idx[i]],b=p[idx[i+1]],c=p[idx[i+2]]
      box.makeEmpty().expandByPoint(a).expandByPoint(b).expandByPoint(c)
      for(const {id:which,rows,all} of active){
        if(!box.intersectsBox(all))continue
        for(const {v,box:s} of rows){
          if(!box.intersectsBox(s))continue
          if(!crossing(a,b,c,...v)&&!crossing(...v,a,b,c))continue
          const name=which+'/'+id+'/'+o.material.name
          add(result.regions[name]??=empty(),hit)
          if(trace){
            const a=o.geometry.attributes.position
            const rec=result.regions[name].bind??=[]
            const j=idx[i]
            rec.push([a.getX(j)/S,1014.7375-a.getY(j)/S,a.getZ(j)/S].map(v=>+v.toFixed(1)))
          }
          if(which.includes('Edge'))result.edges++
          else result.crossings++
          break
        }
      }
    }
  })
  for(const row of Object.values(result.regions)){
    delete row.tested
    clean(row)
  }
  return result
}
