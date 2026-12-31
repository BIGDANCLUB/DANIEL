const fs = require('node:fs')
const assert = require('node:assert/strict')
const validator = require('../cpp_avatar/staff/.cache/node_modules/gltf-validator')
process.chdir(__dirname)
const b = fs.readFileSync('out/field.glb')
const glb = JSON.parse(b.subarray(20,20+b.readUInt32LE(12)))
const bounds = {}
let triangles = 0
for (const node of glb.nodes) {
  if (node.mesh == null) continue
  const primitives = glb.meshes[node.mesh].primitives
  const ps = primitives.map(p => glb.accessors[p.attributes.POSITION])
  const lo = [0,1,2].map(i => Math.min(...ps.map(a => a.min[i])))
  const hi = [0,1,2].map(i => Math.max(...ps.map(a => a.max[i])))
  bounds[node.name] = [lo,hi]
  const count = primitives.reduce((n,p)=>n+glb.accessors[p.indices].count/3,0)
  triangles += count
  console.log(node.name, count, [lo,hi].map(v=>v.map(x=>x.toFixed(4)).join(',')))
}
const van = require('../cars3d/out/geometry_checks.json').van.world_bounds_m
for (const axis of [0,2]) {
  assert(van[0][axis] > bounds.Pad[0][axis] && van[1][axis] < bounds.Pad[1][axis])
}
assert.equal(van[0][1], bounds.Pad[1][1])
assert.equal(bounds.Lot[0][0],-17)
const lot = glb.nodes.find(o => o.name === 'Lot')
const dirt = glb.meshes[lot.mesh].primitives.find(p => glb.materials[p.material].name === 'Dirt')
const floor = glb.accessors[dirt.attributes.POSITION]
assert.deepEqual(floor.min,[-17,0,-12])
assert.deepEqual(floor.max,[17,0,12])
assert(b.length <= 30000000 && triangles <= 500000)
console.log(b.length,'bytes',triangles,'triangles')
validator.validateBytes(b,{uri:'field.glb',maxIssues:60}).then(({issues})=>{
  const {numErrors,numWarnings,numInfos,messages}=issues
  console.log({numErrors,numWarnings,numInfos},messages.slice(0,4))
  assert.equal(numErrors+numWarnings,0)
})
// Inspect the exported vertices, including split vertices on the two swappable boundaries.
function surfacePositions(name, material) {
  const node=glb.nodes.find(o=>o.name===name)
  const prim=glb.meshes[node.mesh].primitives.find(p=>glb.materials[p.material].name===material)
  const a=glb.accessors[prim.attributes.POSITION], v=glb.bufferViews[a.bufferView]
  assert.equal(a.componentType,5126)
  assert.equal(v.byteStride ?? 12,12)
  const pos=new Float32Array(b.buffer,b.byteOffset+28+b.readUInt32LE(12)+(v.byteOffset??0)+(a.byteOffset??0),a.count*3)
  const out=[]
  for(let i=0;i<pos.length;i+=3) out.push([pos[i],pos[i+1],pos[i+2]])
  return out
}
const close=(a,b)=>Math.abs(a-b)<1e-5
const path=surfacePositions('Path','Dirt')
const strip=new Set(surfacePositions('ExitRows','Loam').map(v=>v.join()))
const field=new Set(surfacePositions('Plowed','Loam').map(v=>v.join()))
const pad=surfacePositions('Pad','Dirt')
for(const p of path) {
  const [x,y,z]=p
  if(Math.abs(x)<1.2||close(z,12)) assert.equal(y,0)
  if(close(Math.abs(x),1.6)) assert(field.has(p.join()) && strip.has(p.join()))
}
for(const p of pad) {
  const [x,y,z]=p
  assert.equal(y,0)
  if(close(Math.abs(x),1.6)||close(z,-3.1)) assert(field.has(p.join()))
  if(close(z,3.1)) assert(strip.has(p.join()) && path.some(v=>v.join()===p.join()))
}
for(const wheel of ['FrontL','FrontR','RearL','RearR']) {
  const height=glb.nodes.find(o=>o.name===wheel).translation[1]+bounds[wheel][0][1]
  assert(Math.abs(height)<.001)
}
console.log('Pad, van clearance, path, shared edges and wheel contact OK')
