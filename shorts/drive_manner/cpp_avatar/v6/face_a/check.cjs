const fs=require('node:fs')
const path=require('node:path')
const assert=require('node:assert/strict')
const cp=require('node:child_process')
function asset(file){
  const bytes=fs.readFileSync(file)
  assert.equal(bytes.readUInt32LE(0),0x46546c67)
  assert.equal(bytes.readUInt32LE(8),bytes.length)
  const end=20+bytes.readUInt32LE(12)
  const doc=JSON.parse(bytes.subarray(20,end))
  const data=id=>{
    const a=doc.accessors[id]
    const v=doc.bufferViews[a.bufferView]
    const i=end+8+(v.byteOffset||0)+(a.byteOffset||0)
    return bytes.subarray(i,i+v.byteLength)
  }
  return {doc,bytes,data}
}
function ring({doc:g,data}) {
  const p=g.meshes.find(m=>m.name==='02 / Ears').primitives.find(p=>g.materials[p.material].name==='Minase | complexion')
  const a=p.attributes,b=g.accessors[a.POSITION].count
  const [pos,norm,joints,weights,col]=['POSITION','NORMAL','JOINTS_0','WEIGHTS_0','COLOR_0'].map(k=>data(a[k]))
  const neck=g.skins[0].joints.findIndex(i=>g.nodes[i].name==='neck')
  const scale=1.68/1006
  let maxErrorM=0,maxNormalError=0
  for(let n=0;n<64;n++) {
    const i=b-64+n,th=n*Math.PI/32,s=Math.sin(th),c=Math.cos(th)
    const xyz=[19.5*s,1014.7375-164.115-.020/scale-5.55*c,-5.5+21*c]
    const len=Math.hypot(s/19.5,c/21)
    const ideal=[s/19.5/len,0,c/21/len]
    for(let k=0;k<3;k++){
      maxErrorM=Math.max(maxErrorM,Math.abs(pos.readFloatLE(12*i+4*k)-xyz[k]*scale))
      maxNormalError=Math.max(maxNormalError,Math.abs(norm.readFloatLE(12*i+4*k)-ideal[k]))
      assert.equal(col.readUInt16LE(8*i+2*k),65535)
    }
    assert.equal(joints[4*i],neck)
    assert.equal(weights.readUInt16LE(8*i),65535)
  }
  assert.ok(maxErrorM<1e-7&&maxNormalError<1e-7,'Neck seam')
  return {vertices:64,neckWeight:1,maxErrorM,maxNormalError}
}
module.exports=async function(env){
  const a=asset(path.join(env.base,'out/minase_v4.vrm'))
  const b=asset(path.join(env.base,'out/minase_v5_A_approved.vrm'))
  const c=asset(env.model)
  const validator=require(path.join(env.lib,'gltf-validator'))
  const report=await validator.validateBytes(new Uint8Array(c.bytes),{maxIssues:200})
  env.save('validator',report)
  const {numErrors,numWarnings}=report.issues
  console.log(numErrors,'errors,',numWarnings,'warnings')
  assert.equal(numErrors,0)
  cp.execFileSync('python3',['-B','schema.py'],{stdio:'inherit'})
  const x=b.doc,y=c.doc
  const same=(a,b,label)=>assert.ok(JSON.stringify(a)===JSON.stringify(b),'Different '+label)
  for(const k of ['nodes','skins','extras'])same(x[k],y[k],k)
  assert.ok(b.data(x.skins[0].inverseBindMatrices).equals(c.data(y.skins[0].inverseBindMatrices)))
  same(x.extensions.VRMC_springBone,y.extensions.VRMC_springBone,'spring setup')
  const vrm=y.extensions.VRMC_vrm
  for(const k of ['specVersion','meta','humanoid','lookAt','firstPerson'])same(x.extensions.VRMC_vrm[k],vrm[k],k)
  let min=Infinity,max=-Infinity
  for(const m of y.meshes)for(const p of m.primitives){
    const position=y.accessors[p.attributes.POSITION]
    min=Math.min(min,position.min[1]);max=Math.max(max,position.max[1])
    assert.equal(p.targets?.length||0,m.extras?.targetNames?.length||0)
  }
  const height=max-min
  console.log('Height',height,'m')
  const aPos=x.meshes.flatMap(m=>m.primitives.map(p=>x.accessors[p.attributes.POSITION]))
  const approvedHeight=Math.max(...aPos.map(p=>p.max[1]))-Math.min(...aPos.map(p=>p.min[1]))
  assert.equal(height,approvedHeight,'Height of approved A')
  const keys=[]
  for(const group of ['custom','preset']){
    const e=vrm.expressions[group]
    const original=x.extensions.VRMC_vrm.expressions[group]
    assert.deepEqual(Object.keys(e).sort(),Object.keys(original).sort())
    for(const [k,value] of Object.entries(e)){
      keys.push(k)
      for(const p of ['overrideBlink','overrideMouth','overrideLookAt','isBinary']){
        assert.equal(value[p],original[k][p],k+'.'+p)
      }
      for(const bind of value.morphTargetBinds){
        const mesh=y.meshes[y.nodes[bind.node].mesh]
        const target=mesh.extras.targetNames[bind.index]
        assert.ok(target===k||(k==='blink'&&target.startsWith('blink')))
      }
    }
  }
  assert.equal(keys.length,30)
  const neck=ring(c)
  const runtime=await env.page.evaluate(async()=>{
    const {bones,springs,expressions,takes,mtoon}=await studio.open('v6')
    const {actor,root}=studio.models.v6
    let frames=0
    for(const [k,t] of Object.entries(actor.takes))for(let i=0;i<=t.frames;i++){
      actor.seek(k,i/actor.fps)
      root.traverse(o=>{
        if(o.isBone&&!o.matrixWorld.elements.every(Number.isFinite))throw Error(o.name)
        if(o.morphTargetInfluences&&!o.morphTargetInfluences.every(Number.isFinite))throw Error(o.name)
      })
      frames++
    }
    actor.release()
    return {bones,springs,expressions,takes,frames,outline:mtoon.some(m=>m.name.endsWith('(Outline)')&&m.outline==='screenCoordinates')}
  })
  assert.equal(runtime.frames,734)
  assert.equal(runtime.bones,52);assert.equal(runtime.springs,21)
  assert.equal(runtime.expressions.length,30);assert.equal(runtime.takes.length,11)
  assert.ok(runtime.outline)
  const size={bytes:c.bytes.length,v4Bytes:a.bytes.length,ratio:c.bytes.length/a.bytes.length}
  assert.ok(size.ratio<=2.5)
  env.save('checks',{numErrors,numWarnings,height,neck,size,runtime})
  console.log('Neck',neck,'size',size,'runtime frames',runtime.frames)
}
module.exports.asset=asset
