// The face file supplies the authoritative expressions and secondary rig.
// Build only the lower neck and garment primitives for this join.
const fs=require('node:fs'), path=require('node:path'), cp=require('node:child_process')
const assert=require('node:assert/strict'),crypto=require('node:crypto')
const {V5,load,save,importMeshes,parse,compact,mapUV,stand,bindBody}=require('../body/pack.cjs')
const S=1.68/1006
const face=process.env.FACE||'../face_a/out/minase_v6_face_a.vrm'
const complexion='Minase | complexion'
function position(d,p){
  const a=d.g.accessors[p.attributes.POSITION],b=d.raw(p.attributes.POSITION)
  return new Float32Array(b.buffer,b.byteOffset+(a.byteOffset||0),3*a.count)
}
// Never move the skeleton. Fit the contact surface of the leather soles to
// the height of this crown. The v5 head sits 0.376 mm higher than the new one.
function ground(d){
  const parts=d.g.meshes.flatMap(m=>m.primitives.map(p=>({p,part:parseInt(m.name),a:d.g.accessors[p.attributes.POSITION]})))
  const top=Math.max(...parts.map(({a})=>a.max[1])),bottom=Math.min(...parts.map(({a})=>a.min[1]))
  const dy=top-bottom-1.68
  assert(Math.abs(dy)<.005,'Unexpected head or shoe height')
  for(const {part,p,a}of parts){
    if(part!==18&&part!==19)continue
    const v=position(d,p)
    let lo=Infinity, hi=-Infinity
    for(let i=1;i<v.length;i+=3){
      const t=Math.max(0,Math.min(1,(.027-v[i])/.025))
      v[i]+=dy*t*t*(3-2*t)
      lo=Math.min(lo,v[i]);hi=Math.max(hi,v[i])
    }
    a.min[1]=lo;a.max[1]=hi
  }
  return {top,soleAdjustmentMm:dy*1000}
}
function join(){
  fs.mkdirSync('.tmp',{recursive:true});fs.mkdirSync('out',{recursive:true})
  const d=load(face),g=d.g,source=load(V5)
  const report={head:path.basename(face),sha256:crypto.createHash('sha256').update(fs.readFileSync(face)).digest('hex')}
  assert.deepEqual(g.skins[0].joints,source.g.skins[0].joints)
  assert.deepEqual(d.raw(g.skins[0].inverseBindMatrices),source.raw(source.g.skins[0].inverseBindMatrices))
  const faceImage=d.image(complexion),faceHeight=faceImage.readUInt32BE(20)
  fs.writeFileSync('.tmp/face.png',faceImage)
  fs.writeFileSync('.tmp/porcelain.png',source.image('Minase | porcelain'))
  cp.execFileSync('../body/.tmp/build',['--lower-neck'],{stdio:'inherit'})
  const b=parse(JSON.parse(fs.readFileSync('.tmp/body.json')),fs.readFileSync('.tmp/body.bin'))
  const atlas=fs.readFileSync('.tmp/atlas.png'),h=atlas.readUInt32BE(20)
  const id=name=>{
    const i=g.materials.findIndex(m=>m.name===name)
    assert(i>=0,'Unknown material '+name)
    return i
  }
  const skin=id(complexion),seen=new Set()
  for(const m of g.meshes)for(const p of m.primitives)if(p.material===skin){
    const uv=p.attributes.TEXCOORD_0
    if(!seen.has(uv))mapUV(d,p,(u,v)=>[u,v*faceHeight/h])
    seen.add(uv)
  }
  assert.deepEqual(b.g.meshes.map(m=>parseInt(m.name)).sort((a,b)=>a-b),[8,11,12,13,14,15,16,17,18,19])
  importMeshes(d,b,()=>true,id)
  d.replace(complexion,atlas)
  d.replace('Minase | ribbed merino',fs.readFileSync('.tmp/knit.png'))
  d.replace('Minase | midnight twill',fs.readFileSync('.tmp/skirt.png'))
  bindBody(g)
  stand(g)
  Object.assign(report,ground(d))
  report.dressing=require('./clearance.cjs')(d)
  // The face handoff also invokes a copy of this file from a staging
  // directory with a symlink to the body packer.
  const atelier=path.resolve(path.dirname(require.resolve('../body/pack.cjs')),'../merge')
  report.lengths=require(path.join(atelier,'lengths.cjs'))(d)
  report.rim=require(path.join(atelier,'satin.cjs'))(d)
  report.jaw=require(path.join(atelier,'jaw.cjs'))(d)
  g.asset.generator='Minase Atelier / C++17 v6'
  compact(d)
  const dest=process.argv.includes('--preview')?'.tmp/':'out/'
  save(d,dest+'minase_v6.vrm')
  fs.writeFileSync(dest+'assembly.json',JSON.stringify(report,null,2)+'\n')
}
if(require.main===module){process.chdir(__dirname);join()}
