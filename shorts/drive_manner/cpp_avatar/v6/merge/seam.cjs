const {load,V5}=require('../body/pack.cjs')
const fs=require('node:fs'),assert=require('node:assert/strict')
function seam(){
  const d=load('out/minase_v6.vrm'),{g}=d,base=load(V5).g
  const material='Minase | complexion'
  const skin=g.materials.findIndex(m=>m.name===material)
  const style=m=>{
    const v=structuredClone(m)
    delete v.pbrMetallicRoughness.baseColorTexture.index
    delete v.extensions.VRMC_materials_mtoon.shadeMultiplyTexture.index
    return v
  }
  assert.deepEqual(style(g.materials[skin]),style(base.materials.find(m=>m.name===material)))
  const shared=g.meshes.filter(m=>m.primitives.some(p=>p.material===skin)).map(m=>m.name)
  assert(!g.materials.some(m=>m.name==='Porcelain'))
  function points(id,last) {
    const m=g.meshes.find(m=>parseInt(m.name)===id)
    const a=m.primitives.find(p=>p.material===skin).attributes
    const n=g.accessors[a.POSITION].count
    const positions=d.raw(a.POSITION),normals=d.raw(a.NORMAL)
    const joints=d.raw(a.JOINTS_0),weights=d.raw(a.WEIGHTS_0)
    const read3=(b,i)=>[0,4,8].map(k=>b.readFloatLE(12*i+k))
    return Array.from({length:last},(_,i)=>n-last+i).map(i=>({
      p:read3(positions,i),n:read3(normals,i),joint:joints[i*4],w:weights.readUInt16LE(i*8)
    }))
  }
  const top=points(2,64),lower=points(8,128),S=1.68/1006
  const distance=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]))
  const gaps=[],errors=[],directions=[]
  const used=new Set()
  for(const [i,u]of top.entries()){
    const a=2*Math.PI*i/64
    const exact=[19.5*Math.sin(a),1014.7375-164.115-5.55*Math.cos(a)-.020/S,-5.5+21*Math.cos(a)].map(x=>x*S)
    const l=lower.reduce((a,b)=>distance(u.p,a.p)<distance(u.p,b.p)?a:b)
    used.add(l)
    gaps.push(1000*distance(u.p,l.p));errors.push(1000*distance(u.p,exact))
    directions.push(distance(u.n,l.n))
    for(const v of [l,u]){
      assert.equal(g.nodes[g.skins[0].joints[v.joint]].name,'neck')
      assert.equal(v.w,65535)
    }
  }
  assert.equal(used.size,64)
  const report={vertices:used.size,gapMm:Math.max(...gaps),fromDesignMm:Math.max(...errors),
    maxNormalDifference:Math.max(...directions),bone:'neck',weight:1,material,shared,sameMToonAsV5:true}
  assert(report.gapMm<.001&&report.fromDesignMm<.001&&report.maxNormalDifference<.00002)
  fs.writeFileSync('out/neck.json',JSON.stringify(report,null,2)+'\n')
  console.log(JSON.stringify(report))
}
if(require.main===module){process.chdir(__dirname);seam()}
