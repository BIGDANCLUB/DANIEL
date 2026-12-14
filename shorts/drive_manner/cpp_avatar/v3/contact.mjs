import * as T from 'three'
import {MeshBVH} from 'three-mesh-bvh'
// Refittable collision surfaces built from the actual post-skin, post-morph
// geometry. Ink hulls and the outline on the back of fabric are decorative.
const unit=1.68/1006
const bodies={hair:[4,5,6,7],arms:[8,9,10],earrings:[3],shirt:[11,12,13],belt:[14,15],skirt:[16],legs:[17],boots:[18,19]}
function surface(items,sign=0){
  if(!items.length)return null
  const geom=new T.BufferGeometry()
  let n=0,ids=[]
  for(const o of items){
    const idx=o.geometry.index?.array
    const pos=o.geometry.attributes.position
    for(let i=0;i<(idx?.length??pos.count);i+=3){
      const a=idx?idx[i]:i,b=idx?idx[i+1]:i+1,c=idx?idx[i+2]:i+2
      if(!sign||sign*(pos.getX(a)+pos.getX(b)+pos.getX(c))>0)ids.push(n+a,n+b,n+c)
    }
    n+=o.geometry.attributes.position.count
  }
  geom.setIndex(ids)
  const pos=new T.BufferAttribute(new Float32Array(n*3),3),v=new T.Vector3()
  geom.setAttribute('position',pos)
  let bvh
  return {geom,items,get tree(){return bvh},update(){
    let i=0
    for(const o of items){
      const p=o.geometry.attributes.position
      for(let j=0;j<p.count;j++,i++){
        o.getVertexPosition(j,v)
        v.applyMatrix4(o.matrixWorld).divideScalar(unit)
        pos.setXYZ(i,v.x,1014.7375-v.y,v.z)
      }
    }
    if(!bvh)bvh=new MeshBVH(geom,{maxLeafTris:10})
    else bvh.refit()
  }}
}
function intersection(a,b,verbose){
  const line=new T.Line3(),pt=new T.Vector3()
  const hits=[]
  let count=0
  a.tree.bvhcast(b.tree,new T.Matrix4(),{
    intersectsTriangles(t1,t2){
      if(t1.intersectsTriangle(t2,line,true)){
        count++
        if(verbose&&hits.length<7){
          line.getCenter(pt)
          if(!hits.some(v=>v.distanceTo(pt)<11))hits.push(pt.clone())
        }
        return !verbose
      }
      return false
    }
  })
  if(count)return verbose?[count,...hits.map(v=>v.toArray().map(Math.round))]:true
}
export function contactTester(asset,stage){
  const m={}
  for(const [key,ids] of Object.entries(bodies)){
    const items=[]
    asset.scene.traverse(o=>{
      if(!o.isSkinnedMesh||o.material.name==='Contour')return
      const mi=asset.parser.associations.get(o)?.meshes
      if(mi===undefined)throw Error(o.name)
      const id=parseInt(asset.parser.json.meshes[mi].name)
      if(ids.includes(id))items.push(o)
    })
    m[key]=surface(items)
    if(!m[key])throw Error(key)
    if(['legs','boots'].includes(key)){
      m[key+'L']=surface(items,1);m[key+'R']=surface(items,-1)
    }
  }
  for(const key of ['wheel','seat','beltStrap','table','spoon','dish']){
    const items=[]
    stage.getObjectByName(key)?.traverse(o=>{if(o.isMesh)items.push(o)})
    m[key]=surface(items)
  }
  const pairs=['legsL/legsR','bootsL/bootsR','boots/skirt','legs/skirt','hair/shirt','hair/belt','earrings/shirt','earrings/arms','hair/skirt','hair/arms','earrings/hair','arms/skirt','arms/wheel','skirt/wheel','legs/seat','skirt/seat','hair/seat','beltStrap/shirt','beltStrap/arms','beltStrap/hair','beltStrap/skirt','table/skirt','table/arms','dish/arms','spoon/arms']
  return (verbose=false,extra=[])=>{
    const hits={},active=new Set()
    for(const key of pairs.concat(extra)){
      const [a,b]=key.split('/')
      if(!m[a]||!m[b])continue
      for(const k of [a,b])if(!active.has(k)){m[k].update();active.add(k)}
      const result=intersection(m[a],m[b],verbose)
      if(result)hits[key]=result
    }
    return hits
  }
}
