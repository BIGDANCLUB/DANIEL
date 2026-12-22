// Lock all input samples of A, including its ordinary facial morphs.
// The original chin rim is a prefix of each augmented index/vertex array.
const fs=require('node:fs')
const assert=require('node:assert/strict')
const {load}=require('../body/pack.cjs')
process.chdir(__dirname)
const dst=process.argv.includes('--preview')?'.tmp/':'out/'
const src=load(process.env.FACE||'../face_a/out/minase_v6_face_a.vrm')
const out=load(dst+'minase_v6.vrm')
const material='Minase | complexion'
const height=d=>d.image(material).readUInt32BE(20)
const aHeight=height(src),bHeight=height(out)
const stats={parts:[],attributes:0,primitives:0,morphs:0,atlasSamples:0,originalVertices:0,shoutEdits:0,extraJawVertices:0}
function compare(i,j,where,extra){
  const u=src.g.accessors[i],v=out.g.accessors[j]
  assert.equal(u.componentType,v.componentType,where)
  assert.equal(u.type,v.type,where)
  if(!extra)assert.equal(v.count,u.count,where)
  const a=src.raw(i),b=out.raw(j)
  assert(b.length>=a.length&&a.equals(b.subarray(0,a.length)),where)
}
const faceParts=[1,2,3,7,20,21,22,23,24,25]
for(const m of src.g.meshes){
  const id=parseInt(m.name)
  if(!faceParts.includes(id))continue
  const n=out.g.meshes.find(v=>v.name===m.name)
  assert.deepEqual(m.extras?.targetNames,n.extras?.targetNames)
  assert.equal(m.primitives.length,n.primitives.length)
  stats.parts.push(m.name)
  for(const p of m.primitives){
    const name=src.g.materials[p.material].name
    const q=n.primitives.find(t=>out.g.materials[t.material].name===name)
    const label=m.name+' / '+name
    assert(q,label)
    const count=src.g.accessors[p.attributes.POSITION].count
    stats.primitives++
    stats.originalVertices+=count
    const added=out.g.accessors[q.attributes.POSITION].count-count
    assert(added>=0&&(!added||id===1))
    stats.extraJawVertices+=added
    compare(p.indices,q.indices,label+' indices',added)
    for(const [key,a]of Object.entries(p.attributes)){
      const b=q.attributes[key]
      if(key==='TEXCOORD_0'&&name===material){
        const u=src.raw(a),v=out.raw(b)
        for(let k=0;k<u.length;k+=8){
          assert.equal(u.readFloatLE(k),v.readFloatLE(k))
          assert.equal(Math.fround(u.readFloatLE(k+4)*aHeight/bHeight),v.readFloatLE(k+4))
          stats.atlasSamples++
        }
      }else compare(a,b,label+' '+key,added)
      stats.attributes++
    }
    for(const [k,t]of (p.targets||[]).entries()){
      const target=m.extras.targetNames[k]
      for(const [attr,a]of Object.entries(t)){
        const b=q.targets[k][attr]
        if(id===1&&target==='scream'&&attr==='POSITION'){
          const v=src.raw(p.attributes.POSITION),u=src.raw(a),w=out.raw(b)
          for(let i=0;i<count;i++){
            const x=i*12
            if(u.subarray(x,x+12).equals(w.subarray(x,x+12)))continue
            const y=1014.7375-v.readFloatLE(x+4)*1006/1.68
            assert(y>143&&y<162,'Shout outside lower jaw')
            stats.shoutEdits++
          }
        }else compare(a,b,label+' '+target+' '+attr,added)
        stats.morphs++
      }
    }
  }
}
stats.textures=['Minase | violet slate iris','Minase | mouth interior','Minase | fine fringe','Minase | raven satin']
for(const name of stats.textures)assert(src.image(name).equals(out.image(name)),name)
assert(stats.parts.length>=10&&stats.morphs>0)
fs.writeFileSync(dst+'face_identity.json',JSON.stringify(stats,null,2)+'\n')
console.log('Face A',stats.parts.length,'parts,',stats.originalVertices,'original vertices preserved,',stats.morphs,'target streams checked')

