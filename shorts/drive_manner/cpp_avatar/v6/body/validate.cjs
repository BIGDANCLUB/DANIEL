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
  const bounds=g.meshes.flatMap(m=>m.primitives.map(p=>g.accessors[p.attributes.POSITION]))
  report.bottom=Math.min(...bounds.map(a=>a.min[1]))
  report.height=Math.max(...bounds.map(a=>a.max[1]))-report.bottom
  const original=h.extras.minasePerformance
  assert.deepEqual(g.skins[0].joints,h.skins[0].joints)
  for(const id of g.skins[0].joints)assert.deepEqual(g.nodes[id],h.nodes[id])
  assert.deepEqual(d.raw(g.skins[0].inverseBindMatrices),b.raw(h.skins[0].inverseBindMatrices))
  report.joints=g.skins[0].joints.length
  const matches=report.matches={jointNamesAndParents:true,bindPose:true}
  if(ext) {
    const set=e=>Object.keys({...e.expressions.preset,...e.expressions.custom}).sort()
    report.humanBones=Object.keys(ext.humanoid.humanBones).length
    report.takes=Object.keys(g.extras.minasePerformance.takes)
    report.expressions=set(ext)
    assert.deepEqual(ext.humanoid,other.humanoid)
    assert.deepEqual(ext.meta,other.meta)
    assert.deepEqual(g.extensions.VRMC_springBone,h.extensions.VRMC_springBone)
    assert.equal(g.extras.minasePerformance.fps,original.fps)
    assert.equal(report.humanBones,52)
    assert.equal(report.takes.length,11)
    // 角度用の形「slant」だけは v6 で足した物
    assert.deepEqual(report.expressions.filter(k=>k!=='slant'),set(other))
    assert.deepEqual(Object.keys(ext.expressions.preset).sort(),Object.keys(other.expressions.preset).sort())
    assert.deepEqual(report.takes,Object.keys(h.extras.minasePerformance.takes))
    for(const k of report.takes)assert.equal(g.extras.minasePerformance.takes[k].frames,h.extras.minasePerformance.takes[k].frames)
    for(const e of Object.values({...ext.expressions.custom,...ext.expressions.preset}))for(const b of e.morphTargetBinds||[]){
      const mesh=g.meshes[g.nodes[b.node].mesh]
      assert(mesh.extras.targetNames[b.index],mesh.name)
    }
    Object.assign(matches,{humanoid:true,springs:true,meta:true,expressionNames:true,performanceNamesAndFrames:true})
  }else{
    report.takes=g.animations.map(a=>a.name)
    assert.deepEqual(report.takes,Object.keys(original.takes))
    const {thumbnailImage,...meta}=other.meta
    assert.deepEqual(g.extras.minaseMeta,meta)
    for(const clip of g.animations){
      const frames=original.takes[clip.name].frames
      for(const s of clip.samplers){
        const a=g.accessors[s.input]
        assert.equal(a.count,frames+1)
        assert(Math.abs(a.max[0]*original.fps-frames)<1e-4)
      }
    }
    Object.assign(matches,{metadataExcludingThumbnail:true,performanceNamesAndFrames:true})
  }
  const dest=where+'/validator_'+file.split('.').at(-1)+'.json'
  fs.writeFileSync(dest,JSON.stringify(report,null,2)+'\n')
  console.log(JSON.stringify({...report,takes:report.takes?.length,expressions:report.expressions?.length}))
  assert.equal(report.errors,0);assert(report.vsV4<=2.5)
  assert(Math.abs(report.height-(+process.env.HEIGHT||1.68))<.000001)
}
if(require.main===module)validate(process.argv[2]||'out/minase_v6_body.vrm',process.argv[3]).catch(e=>{console.error(e);process.exitCode=1})
module.exports={validate}
