const assert = require('node:assert/strict'),
  fs = require('node:fs')
const validator = require(
  fs.existsSync('node_modules/gltf-validator')
    ? 'gltf-validator'
    : '../kanamori/.cache/v2/node_modules/gltf-validator',
)
function load(file) {
  const bytes = fs.readFileSync(file)
  assert.equal(bytes.length, bytes.readUInt32LE(8))
  const end = 20 + bytes.readUInt32LE(12),
    json = JSON.parse(bytes.subarray(20, end))
  function data(i) {
    const a = json.accessors[i],
      v = json.bufferViews[a.bufferView]
    assert.ok(!a.sparse && !v.byteStride && !a.byteOffset)
    const start = end + 8 + (v.byteOffset ?? 0)
    return bytes.subarray(start, start + v.byteLength)
  }
  return { bytes, json, data }
}
async function check() {
  const a = load('../kanamori/out/kanamori_v2.vrm'),
    b = load('out/kanamori_v3.vrm')
  const x = a.json,
    y = b.json
  assert.ok(b.bytes.length <= 45000000)
  for (const k of ['nodes', 'skins', 'extensions', 'scenes', 'animations']) assert.deepEqual(y[k], x[k], k)
  assert.ok(a.data(x.skins[0].inverseBindMatrices).equals(b.data(y.skins[0].inverseBindMatrices)))
  assert.deepEqual(
    y.materials.map((m) => m.name),
    x.materials.map((m) => m.name),
  )
  assert.equal(y.meshes.length, x.meshes.length)
  let vertices = 0,
    triangles = 0,
    draws = 0,
    deltaArrays = 0
  for (const [i, p] of x.meshes.entries()) {
    const q = y.meshes[i]
    for (const k of ['name', 'extras', 'weights']) assert.deepEqual(q[k], p[k])
    assert.deepEqual(
      p.primitives.map((v) => v.material),
      q.primitives.map((v) => v.material),
      p.name,
    )
    for (const [j, v] of p.primitives.entries()) {
      const w = q.primitives[j]
      vertices += y.accessors[w.attributes.POSITION].count
      triangles += y.accessors[w.indices].count / 3
      draws++
      const same = (ia, ib) => assert.ok(a.data(ia).equals(b.data(ib)), p.name + ' ' + j)
      if (v.targets) {
        for (const key of ['POSITION', 'JOINTS_0', 'WEIGHTS_0']) same(v.attributes[key], w.attributes[key])
        same(v.indices, w.indices)
        assert.equal(v.targets.length, w.targets.length)
        for (const [k, t] of v.targets.entries()) {
          same(t.POSITION, w.targets[k].POSITION)
          deltaArrays++
        }
      }
    }
  }
  const { issues } = await validator.validateBytes(new Uint8Array(b.bytes))
  const stats = {
    bytes: b.bytes.length,
    vertices,
    triangles,
    draws,
    joints: y.skins[0].joints.length,
    expressions: Object.keys(y.extensions.VRMC_vrm.expressions.preset),
    deltaArrays,
    errors: issues.numErrors,
    warnings: issues.numWarnings,
    messages: issues.messages.filter((m) => m.severity <= 1).slice(0, 6),
  }
  console.log(stats)
  assert.equal(issues.numErrors, 0)
  fs.writeFileSync('out/review/checks.json', JSON.stringify(stats, null, 2) + '\n')
}
check()
