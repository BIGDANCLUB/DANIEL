// Geometry checks on the fully skinned export, in drawing coordinates.
// Seams shared by the jacket and sleeves, the cuff, the seams at the
// knuckles and the lining under the lapel are intentional joins.
window.checkFit=key=>{
  const {T,scene,meshes}=window.ctx
  const unit=1.8/1224
  const slots={}
  // Use the dominant skin weight to separate digits from the palm.
  // Ignore the root where finger and palm are deliberately joined.
  const digits=['Thumb','Index','Middle','Ring','Little']
  const fingerGroups={}
  for(const side of ['left','right']){
    for(const k of ['Hand',...digits]){
      fingerGroups[side+k]=[]
      fingerGroups[side+k+'Tip']=[]
    }
  }
  function meshNumber(m){
    for(let a=m;a;a=a.parent){
      if(/^\d\d/.test(a.name))return Number(a.name.slice(0,2))
    }
    return 0
  }
  function build(id){
    let list=[]
    for(const m of [...meshes,...window.props.children]){
      if(meshNumber(m)!==id||m.material.name==='Contour')continue
      const attr=m.geometry.attributes, pts=[], ix=m.geometry.index.array
      for(let i=0;i<attr.position.count;i++){
        const p=m.getVertexPosition(i,new T.Vector3()).applyMatrix4(m.matrixWorld).divideScalar(unit)
        p.y=1234-p.y
        pts.push(p)
      }
      const joints=id===12?m.skeleton.bones.map(b=>b.name):null
      for(let i=0;i<ix.length;i+=3){
        const a=pts[ix[i]],b=pts[ix[i+1]],c=pts[ix[i+2]]
        const lo=new T.Vector3().copy(a).min(b).min(c),hi=new T.Vector3().copy(a).max(b).max(c)
        const t={a,b,c,lo,hi}
        list.push(t)
        if(joints){
          const label=joints[attr.skinIndex.getX(ix[i])]
          const key=label.replace(/(Intermediate|Distal|Metacarpal|Proximal)$/,'')
          if(!fingerGroups[key])continue
          fingerGroups[key].push(t)
          if(/(Intermediate|Distal)$/.test(label))fingerGroups[key+'Tip'].push(t)
        }
      }
    }
    if(!list.length)throw Error('Geometry missing for '+id)
    return list
  }
  const get=id=>slots[id]??=build(id)
  const ray=new T.Ray(),point=new T.Vector3()
  function hit(a,b,t){
    ray.origin.copy(a)
    const length=ray.direction.subVectors(b,a).length()
    if(length<1e-8)return false
    ray.direction.multiplyScalar(1/length)
    return ray.intersectTriangle(t.a,t.b,t.c,false,point)&&point.distanceToSquared(a)<length*length
  }
  const trace=(s,t)=>hit(s.a,s.b,t)||hit(s.b,s.c,t)||hit(s.c,s.a,t)
  function compare(lhs,rhs){
    const a=get(lhs),b=get(rhs)
    const bins={}
    const step=17
    for(const tri of a){
      for(let j=Math.floor(tri.lo.y/step);j<=Math.floor(tri.hi.y/step);j++)(bins[j]??=[]).push(tri)
    }
    const collisions=[]
    for(const s of b){
      for(let j=Math.floor(s.lo.y/step);j<=Math.floor(s.hi.y/step);j++){
        if(!bins[j])continue
        for(const t of bins[j]){
          if(Math.floor(Math.max(s.lo.y,t.lo.y)/step)!==j||s.lo.x>t.hi.x||s.hi.x<t.lo.x||s.lo.z>t.hi.z||s.hi.z<t.lo.z||s.lo.y>t.hi.y||s.hi.y<t.lo.y)continue
          if(trace(s,t)||trace(t,s)){
            collisions.push(point.clone())
          }
        }
      }
    }
    if(collisions.length===0)return 0
    const bounds=new T.Box3().setFromPoints(collisions)
    const round=p=>p.toArray().map(v=>Math.round(v))
    return [collisions.length,round(bounds.min),round(bounds.max)]
  }
  const stats={}
  for(const [lhs,rhs] of [[12,14],[12,17],[12,10],[13,14],[13,17],[11,17],[17,14],[17,16],[10,14],[16,14],[11,14],[13,11],[17,18],[9,8],[9,10],[1,15],[4,1]]){
    stats[lhs+'-'+rhs]=compare(lhs,rhs)
  }
  Object.assign(slots,fingerGroups)
  for(const side of ['left','right']){
    for(let i=0;i<digits.length;i++){
      const lhs=side+digits[i]
      stats[lhs+'Tip-Hand']=compare(lhs+'Tip',side+'Hand')
      for(const rhs of digits.slice(i+1)){
        stats[lhs+'-'+rhs]=compare(lhs,side+rhs)
      }
    }
  }
  const groups=[...new Set(window.props.children.map(meshNumber))]
  for(const id of groups)for(const number of [1,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18]){
    const hits=compare(id,number)
    stats[id+'-'+number]=hits
  }
  return stats
}
