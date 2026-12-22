// The two films override upper body, neck and wrist rotations after seek().
// Inspect the frame-specific joint palettes saved by films.cjs.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {motion}=require('./motion.cjs')
process.chdir(__dirname)
const key=process.argv[2]||'body'
const root=key==='body'?'out':'../merge/out'
const file=path.join(root,key==='body'?'minase_v6_body.vrm':'minase_v6.vrm')
process.env.PROPS='.tmp/film-'+key+'.json'
const only=Object.keys(JSON.parse(fs.readFileSync(process.env.PROPS)))
assert.equal(only.length,16)
const frames=JSON.parse(fs.readFileSync(path.join(root,'films.json')))
const options={only,hair:key==='v6',out:root}
for(const kind of ['motion','skin']){
  if(kind==='skin')process.env.SELF='8'
  else delete process.env.SELF
  const result=motion(file,options)
  const target=path.join(root,'film_'+kind+'.json')
  const src=kind==='skin'?'.tmp/self8.json':path.join(root,'scan_preview.json')
  fs.renameSync(src,target)
  if(Object.keys(result.hits).length)console.warn('Check',target)
}
const calls=frames.results.filter(r=>r.phone)
console.log('Phone intersections',calls.map(r=>[r.frame,r.phone.crossings]))
