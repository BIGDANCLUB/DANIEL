// Standard glTF animation channels for applications without VRM support.
// Bake VRM expression blending into weights using the actual node binds,
// since different meshes have different target counts and orders.
const {load,compact,save}=require('../body/pack.cjs')
const assert=require('node:assert/strict')
function glb(){
  const d=load('out/minase_v6.vrm'),g=d.g
  const {takes,fps}=g.extras.minasePerformance
  const vrm=g.extensions.VRMC_vrm
  const expressions={...vrm.expressions.preset,...vrm.expressions.custom}
  const bone=n=>vrm.humanoid.humanBones[n]?.node??g.nodes.findIndex(x=>x.name===n)
  function make(a,type,count,more={}){
    const data=Float32Array.from(a)
    assert(data.every(Number.isFinite))
    const bufferView=d.buffers.length
    d.buffers.push(Buffer.from(data.buffer))
    g.bufferViews.push({buffer:0,byteLength:data.byteLength})
    return g.accessors.push({bufferView,type,count,componentType:5126,...more})-1
  }
  g.animations=Object.entries(takes).map(([name,t])=>{
    const channels=[],samplers=[],n=t.frames+1
    const times=Array.from({length:n},(_,i)=>i/fps)
    const input=make(times,'SCALAR',n,{min:[0],max:[Math.fround(t.frames/fps)]})
    function add(node,path,data,type,count){
      assert(node>=0)
      const output=make(data,type,count)
      channels.push({sampler:samplers.length,target:{node,path}})
      samplers.push({input,output,interpolation:'LINEAR'})
    }
    const tracks=[],weights=new Map()
    for(const [k,a]of t.tracks){
      if(k[0]==='$'){
        const key=k.slice(1),expr=expressions[key]
        assert(expr,key)
        tracks.push({key,expr,a})
        for(const {node}of expr.morphTargetBinds||[])if(!weights.has(node)){
          const len=g.meshes[g.nodes[node].mesh].extras.targetNames.length
          weights.set(node,{values:new Float32Array(len*n),len})
        }
      }else{
        const root=k==='@hips',len=root?3:4
        assert(a.length===len||a.length===n*len)
        const flat=a.length===len?Array.from({length:n},()=>a).flat():a
        add(bone(root?'hips':k),root?'translation':'rotation',flat,root?'VEC3':'VEC4',n)
      }
    }
    for(let i=0;i<n;i++){
      const blend={Blink:1,Mouth:1,LookAt:1}
      for(const rec of tracks){
        const {a,expr}=rec
        const v=Math.min(1,Math.max(0,a.length===1?a[0]:a[i]))
        rec.w=expr.isBinary?Number(v>.5):v
        for(const kind of Object.keys(blend)){
          const mode=expr['override'+kind]
          if(mode==='block'&&rec.w>0)blend[kind]=0
          if(mode==='blend')blend[kind]=Math.max(0,blend[kind]-rec.w)
        }
      }
      for(const {key,expr,w}of tracks){
        const f=key.startsWith('blink')?blend.Blink:key.startsWith('look')?blend.LookAt:
              ['aa','ih','ee','ou','oh'].includes(key)?blend.Mouth:1
        for(const {node,index,weight}of expr.morphTargetBinds||[]){
          const {values,len}=weights.get(node)
          values[i*len+index]+=w*f*weight
        }
      }
    }
    for(const [node,{values}]of weights)if(values.some(x=>x!==0))add(node,'weights',values,'SCALAR',values.length)
    return {name,channels,samplers}
  })
  // Preserve authorship and usage information, without a dangling reference
  // to a VRM thumbnail after removing the VRM-specific extension block.
  const {thumbnailImage,...metadata}=vrm.meta
  g.extras={minaseMeta:metadata}
  delete g.extensions
  g.extensionsUsed=['KHR_materials_unlit']
  for(const m of g.materials){
    m.extensions={KHR_materials_unlit:{}}
    delete m.emissiveFactor
  }
  compact(d)
  save(d,'out/minase_v6.glb')
}
if(require.main===module){process.chdir(__dirname);glb()}
module.exports={glb}
