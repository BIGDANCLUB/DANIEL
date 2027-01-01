import * as T from 'three'
import { MeshBVH } from '/lib/three-mesh-bvh/src/index.js'
import { plan } from '../../omairi3d/gait.mjs'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { coatDriver } from './look.mjs'

const I=new T.Matrix4(),v=new T.Vector3()
export async function check(m,brief){
 const faults={}
 function prepare(root,origin,web){
 const pieces={}
 function add(o,key,filter=()=>true){
 const g=new T.BufferGeometry()
 const a=o.geometry.attributes.position
 const p=new T.BufferAttribute(new Float32Array(a.count*3),3)
 g.setAttribute('position',p)
 const index=o.geometry.index.array
 const faces=[]
 for(let j=0;j<index.length;j+=3)if(filter(a,index[j]))faces.push(index[j],index[j+1],index[j+2])
 g.setIndex(faces)
 pieces[key]={g,update(){
 for(let i=0;i<p.count;i++)o.getVertexPosition(i,v).applyMatrix4(o.matrixWorld).sub(origin).toArray(p.array,3*i)
 if(!g.boundsTree)g.boundsTree=new MeshBVH(g)
 else g.boundsTree.refit()
 g.computeBoundingBox()
 }}
 }
 root.traverse(o=>{
 if(!o.isSkinnedMesh||o.userData.line)return
 const k=o.name
 if(k.includes('arms'))add(o,'Hands',(a,i)=>Math.abs(a.getX(i))>.554)
 if(/Nails/.test(k))add(o,'Nails')
 if(/^(Lengths|HairInner|Fringe|Face|Hood|Bodice.*|Denim|Sleeves)$/.test(k))add(o,k)
 if(k==='Sleeves') for(const s of [-1,1])add(o,'cap'+s,(a,i)=>a.getX(i)*s>0&&a.getX(i)*s<.2)
 })
 if(web){add(web.children[0],'lap');add(web.children[3],'diagonal')}
 return (label,t)=>{
 for(const p of Object.values(pieces))p.update()
 function test(a,b,need=false){
 const g=pieces[a].g,h=pieces[b].g
 let point=null
 if(g.boundingBox.intersectsBox(h.boundingBox))g.boundsTree.bvhcast(h.boundsTree,I,{intersectsTriangles(x,y){
 if(!x.intersectsTriangle(y))return false
 point=x.a.toArray().map(f=>Math.round(f*1000))
 return true
 }})
 if(!!point!==need){
 const id=label+' '+a+' '+b
 faults[id]??={point,frames:[]}
 faults[id].frames.push(t)
 }
 }
 const torso=['BodiceMelton','BodiceFacing']
 for(const k of ['Hands','Nails'])for(const f of [...torso,'Sleeves','Face','BodiceTassels','Hood'])test(k,f)
 for(const k of torso)test('Denim',k)
 for(const k of ['Lengths','HairInner','Fringe','Face'])for(const f of ['BodiceCheck','BodiceTassels','Hood'])test(k,f)
 for(const s of [-1,1])test('cap'+s,'BodiceMelton',true)
 if(web)for(const k of Object.keys(pieces).filter(k=>k.startsWith('Bodice')))for(const band of ['lap','diagonal'])test(band,k)
 }
 }
 const verify=prepare(m.actor,new T.Vector3())
 m.pose()
 verify('stand',0)
 const N=brief?1:16
 for(const key of ['reach','raise'])for(let i=1;i<=N;i++){m.pose(key,{},null,i/N);verify(key,i)}
 for(let i=0;i<=N*3;i++){
 m.walk(plan(brief?.89:i/(N*3)*2.3,0,1.8,.9,.45))
 verify('walk',i)
 }
 const car=(await new GLTFLoader().loadAsync('/exit3d/out/mob2_compact.glb')).scene
 const d=await coatDriver(car)
 const hip=d.bone('hips').getWorldPosition(new T.Vector3())
 prepare(d.S,hip,d.group.children[1])('drive',0)
 return faults
}
