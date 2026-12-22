const {ROOT,load,V5}=require('./pack.cjs')
const fs=require('node:fs'),assert=require('node:assert/strict')
const validator=require(ROOT+'/v3/.cache/node_modules/gltf-validator')
const v4=ROOT+'/out/minase_v4.vrm'
const size=p=>fs.statSync(p).size
async function validate(file,where='out') {
  const data=fs.readFileSync(file)
  const check=await validator.validateBytes(new Uint8Array(data),{maxIssues:200})
  const d=load(file),b=load(V5),g=d.g,h=b.g
  const ext=g.extensions?.VRMC_vrm,other=h.extensions.VRMC_vrm
  const report={errors:check.issues.numErrors,warnings:check.issues.numWarnings,
    bytes:data.length,vsV4:data.length/size(v4),triangles:check.info.totalTriangleCount,
    messages:check.issues.messages.filter(m=>m.severity<=1).slice(0,14)}
  if(ext) {
    const set=e=>Object.keys({...e.expressions.preset,...e.expressions.custom}).sort()
    report.humanBones=Object.keys(ext.humanoid.humanBones).length
    report.takes=Object.keys(g.extras.minasePerformance.takes)
    report.expressions=set(ext)
    assert.deepEqual(ext.humanoid,other.humanoid)
    assert.deepEqual(ext.meta,other.meta)
    assert.deepEqual(g.skins[0].joints,h.skins[0].joints)
    assert.deepEqual(g.nodes.slice(0,73),h.nodes.slice(0,73))
    assert.deepEqual(d.raw(g.skins[0].inverseBindMatrices),b.raw(h.skins[0].inverseBindMatrices))
    assert.deepEqual(report.takes,Object.keys(h.extras.minasePerformance.takes))
    for(const k of report.takes)assert.equal(g.extras.minasePerformance.takes[k].frames,h.extras.minasePerformance.takes[k].frames)
    for(const k of set(other))assert(report.expressions.includes(k),'Missing '+k)
    for(const e of Object.values({...ext.expressions.custom,...ext.expressions.preset}))for(const b of e.morphTargetBinds||[]){
      const mesh=g.meshes[g.nodes[b.node].mesh]
      assert(mesh.extras.targetNames[b.index],mesh.name)
    }
    const bounds=g.meshes.flatMap(m=>m.primitives.map(p=>g.accessors[p.attributes.POSITION]))
    report.bottom=Math.min(...bounds.map(a=>a.min[1]))
    report.height=Math.max(...bounds.map(a=>a.max[1]))-report.bottom
    report.matches={humanoid:true,bindPose:true,meta:true,performanceNamesAndFrames:true}
  }
  const dest=where+'/validator_'+file.split('.').at(-1)+'.json'
  fs.writeFileSync(dest,JSON.stringify(report,null,2)+'\n')
  console.log(JSON.stringify({...report,takes:report.takes?.length,expressions:report.expressions?.length}))
  assert.equal(report.errors,0);assert(report.vsV4<=2.5)
  if(ext)assert(Math.abs(report.height-1.68)<.0001)
}
if(require.main===module)validate(process.argv[2]||'out/minase_v6_body.vrm',process.argv[3]).catch(e=>{console.error(e);process.exitCode=1})
module.exports={validate}
