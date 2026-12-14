import * as T from 'three'
import {MeshBVH} from 'three-mesh-bvh'
// Refittable collision surfaces built from the actual post-skin, post-morph
// geometry. Ink hulls and the outline on the back of fabric are decorative.
const unit=1.72/1218
const bodies={head:[1,2,3],collar:[9],body:[10],sleeve:[11],hand:[12],bib:[13],apron:[14],ribbon:[15],waist:[16],legs:[17],shoes:[18]}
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
  return {geom,items,get tree(){return bvh},pos,update(){
    let i=0
    for(const o of items){
      const p=o.geometry.attributes.position
      for(let j=0;j<p.count;j++,i++){
        o.getVertexPosition(j,v)
        v.applyMatrix4(o.matrixWorld).divideScalar(unit)
        pos.setXYZ(i,v.x,1234-v.y,v.z)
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
export function contactTester(asset,table,dish){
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
    if(['hand'].includes(key)){
      m[key+'L']=surface(items,1);m[key+'R']=surface(items,-1)
    }
  }
  for(const [name,obj] of [['table',table],['dish',dish]]){
    const items=[]
    obj.traverse(o=>{if(o.isMesh&&!o.material.transparent)items.push(o)})
    m[name]=surface(items)
  }
  const ordinary=['head/collar','handL/handR','hand/bib','hand/waist','hand/apron','hand/body','sleeve/bib','sleeve/waist','sleeve/apron','apron/legs','ribbon/legs','shoes/apron']
  const carry=['dish/hand','dish/sleeve','dish/bib','dish/waist','dish/apron']
  const place=['table/hand','table/sleeve','table/legs','table/apron','table/shoes']
  return (take,verbose=false)=>{
    const hits={},active=new Set(),pairs=[...ordinary]
    if(take==='Place'||take==='Carry')pairs.push(...carry)
    if(take==='Place')pairs.push(...place)
    for(const key of pairs){
      const [a,b]=key.split('/')
      for(const k of [a,b])if(!active.has(k)){m[k].update();active.add(k)}
      const result=intersection(m[a],m[b],verbose)
      if(result)hits[key]=result
    }
    const ground={}
    for(const k of ['shoes','hand']){
      const h=m[k].pos
      let y=-Infinity
      for(let i=0;i<h.count;i++)y=Math.max(y,h.getY(i))
      ground[k]=y
    }
    return {pairs,hits,ground}
  }
}
