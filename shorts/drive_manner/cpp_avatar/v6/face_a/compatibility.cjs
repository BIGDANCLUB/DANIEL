// Read-only integration test. assemble.cjs writes relative to its own
// directory, so run identical copies under this project's scratch space.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process')
const assert=require('node:assert/strict'),crypto=require('node:crypto')
const {asset}=require('./check.cjs')
const folder=path.resolve('.tmp/fit'),work=path.join(folder,'merge')
const base=path.resolve(process.env.FACE_DRAFT?'.tmp/draft':'out')
const input=path.join(base,'minase_v6_face_a.vrm')
const sha=file=>crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex')
const read=file=>JSON.parse(fs.readFileSync(path.join(work,'out',file+'.json')))
const env={...process.env,FACE:input}
const mkdir=dir=>fs.mkdirSync(dir,{recursive:true})
const relative=(dst,src)=>{
  const link=path.join(folder,dst),file=path.resolve(src)
  if(!fs.existsSync(link))fs.symlinkSync(file,link)
  assert.equal(fs.realpathSync(link),file)
}
mkdir(work)
mkdir(path.join(folder,'body/.tmp'))
relative('body/pack.cjs','../body/pack.cjs')
relative('body/.tmp/build','../body/.tmp/build')
relative('base_cc0','../base_cc0')
const scripts={}
for(const name of ['assemble.cjs','clearance.cjs','seam.cjs']){
  const file=path.join(work,name),src=path.resolve('../merge',name)
  fs.copyFileSync(src,file)
  assert.equal(sha(src),sha(file))
  scripts[name]=sha(file)
}
async function check(){
  for(const name of ['assemble','seam'])cp.execFileSync(process.execPath,[name+'.cjs'],{cwd:work,env,stdio:'inherit'})
  const model=path.join(work,'out/minase_v6.vrm')
  const link=read('assembly'),neck=read('neck')
  assert.equal(link.sha256,sha(input))
  const v=asset(model),g=v.doc
  const a=asset(input).doc
  for(const key of ['meta','humanoid','lookAt'])assert.deepStrictEqual(g.extensions.VRMC_vrm[key],a.extensions.VRMC_vrm[key])
  assert.deepStrictEqual(g.extensions.VRMC_springBone,a.extensions.VRMC_springBone)
  const points=g.meshes.flatMap(m=>m.primitives.map(p=>g.accessors[p.attributes.POSITION]))
  const height=Math.max(...points.map(p=>p.max[1]))-Math.min(...points.map(p=>p.min[1]))
  assert.ok(Math.abs(height-1.68)<1e-5)
  const v4=fs.statSync('../../out/minase_v4.vrm').size
  const report=await require('../../v3/.cache/node_modules/gltf-validator').validateBytes(new Uint8Array(v.bytes),{maxIssues:80})
  const {numErrors,numWarnings}=report.issues
  assert.equal(numErrors,0)
  assert.ok(v.bytes.length/v4<=2.5)
  const palette=JSON.parse(cp.execFileSync('python3',['-B','palette.py',input,model],{encoding:'utf8'}))
  const result={palette,utc:new Date().toISOString(),scripts,bodyBuild:sha('../body/.tmp/build'),link,neck,height,bytes:v.bytes.length,ratio:v.bytes.length/v4,numErrors,numWarnings}
  fs.writeFileSync(path.join(base,'integration.json'),JSON.stringify(result,null,2)+'\n')
  console.log('FACE import and seam OK',height,'m',v.bytes.length,'bytes',numErrors,'errors')
}
check().catch(e=>{console.error(e);process.exitCode=1})
