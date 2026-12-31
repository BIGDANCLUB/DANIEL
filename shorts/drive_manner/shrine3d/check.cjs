const fs = require('node:fs')
const assert = require('node:assert/strict')
const validator = require('../cpp_avatar/staff/.cache/node_modules/gltf-validator')
process.chdir(__dirname)
const b = fs.readFileSync('out/shrine.glb')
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
const node = name => glb.nodes.find(o => o.name === name)
const primitive = (name,mat) => glb.meshes[node(name).mesh].primitives.find(p=>glb.materials[p.material].name===mat)
const close = (a,b) => assert(Math.abs(a-b)<.00001,`${a} != ${b}`)
for (const [obj,mat] of [['Open','Gravel'], ['Closed','Swept']]) {
  const floor = glb.accessors[primitive(obj,mat).attributes.POSITION]
  assert.deepEqual(floor.min,[-21,0,-11])
  assert.deepEqual(floor.max,[9,0,11])
  assert.equal(van[0][1],floor.max[1])
}
assert.equal(bounds.Goza[0][1],0)
assert(van[0][2]>-3.05 && van[1][2]<3.05)
for(const s of [-1,1]) {
  const gate=s<0?'GateL':'GateR'
  const [x,y,z]=node(gate).translation
  close(x,s*2.5)
  close(y,0)
  close(z,11)
  close(bounds[gate][1][1],1.251)
  // At 90° the two leaves and their signs fit within 17cm of the hinge axes.
  assert(bounds[gate][0][2]>-.17 && bounds[gate][1][2]<.17)
  assert(Math.abs(van[s<0?0:1][0])<1.6-.052)
}
const sign=glb.accessors[primitive('Sign','Paint').attributes.POSITION]
close(sign.max[0]-sign.min[0],4.2)
close(sign.max[1]-sign.min[1],3)
assert(b.length<=30000000 && triangles<=500000)
console.log(b.length,'bytes',triangles,'triangles')
validator.validateBytes(b,{uri:'shrine.glb',maxIssues:60}).then(({issues})=>{
  const {numErrors,numWarnings,numInfos,messages}=issues
  console.log({numErrors,numWarnings,numInfos},messages.slice(0,5))
  assert.equal(numErrors+numWarnings,0)
})
