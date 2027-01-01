const fs = require('node:fs'),
  assert = require('node:assert/strict')
const validator = require(
  fs.existsSync('node_modules/gltf-validator')
    ? 'gltf-validator'
    : '../kanamori/.cache/v2/node_modules/gltf-validator',
)
function read(file) {
  const bytes = fs.readFileSync(file),
    end = 20 + bytes.readUInt32LE(12)
  assert.equal(bytes.length, bytes.readUInt32LE(8))
  const g = JSON.parse(bytes.subarray(20, end))
  function data(i) {
    const a = g.accessors[i],
      v = g.bufferViews[a.bufferView]
    assert(!a.sparse && !a.byteOffset && !v.byteStride)
    const start = end + 8 + (v.byteOffset || 0)
    return bytes.subarray(start, start + v.byteLength)
  }
  return { bytes, g, data }
}
async function check(name) {
  const file = fs.readdirSync('out').find((f) => f.startsWith(name + '_v') && f.endsWith('.vrm'))
  const d = name.startsWith('mob') ? 'mobs' : name === 'priest' ? 'shrine' : name
  const a = read('../' + d + '/out/' + file.replace(/v(\d)/, (_, n) => 'v' + (n - 1))),
    b = read('out/' + file),
    x = a.g,
    y = b.g
  assert(b.bytes.length <= 25000000)
  for (const k of ['nodes', 'skins', 'extensions', 'scenes', 'animations', 'extras']) {
    assert.deepEqual(y[k], x[k], k)
  }
  const same = (i, j = i) => assert(a.data(i).equals(b.data(j)), name + ' accessor ' + i)
  for (const s of x.skins) same(s.inverseBindMatrices)
  assert.deepEqual(
    y.materials.map((m) => m.name),
    x.materials.map((m) => m.name),
  )
  assert.equal(x.meshes.length, y.meshes.length)
  let draws = 0,
    morphs = 0,
    triangles = 0
  for (const [i, mesh] of x.meshes.entries()) {
    const q = y.meshes[i]
    for (const key of ['name', 'extras', 'weights']) assert.deepEqual(q[key], mesh[key])
    assert.deepEqual(
      q.primitives.map((v) => v.material),
      mesh.primitives.map((v) => v.material),
    )
    for (const [j, p] of mesh.primitives.entries()) {
      const w = q.primitives[j]
      draws++
      triangles += y.accessors[w.indices].count / 3
      assert.deepEqual(p.targets, w.targets)
      if (p.targets) {
        for (const key of ['POSITION', 'JOINTS_0', 'WEIGHTS_0'])
          same(p.attributes[key], w.attributes[key])
        same(p.indices, w.indices)
        for (const t of p.targets)
          for (const accessor of Object.values(t)) {
            same(accessor)
            morphs++
          }
      }
      for (const key of ['JOINTS_0', 'WEIGHTS_0']) {
        if (key in p.attributes) {
          const src = a.data(p.attributes[key])
          assert(src.equals(b.data(w.attributes[key]).subarray(0, src.length)))
        }
      }
    }
  }
  const { issues } = await validator.validateBytes(new Uint8Array(b.bytes))
  const stats = {
    file,
    bytes: b.bytes.length,
    joints: y.skins[0].joints.length,
    draws,
    triangles,
    morphs,
    boneDiff: 0,
    expressionDiff: 0,
    errors: issues.numErrors,
    warnings: issues.numWarnings,
    messages: issues.messages.filter((m) => m.severity <= 1).slice(0, 4),
  }
  console.log(stats)
  assert.equal(stats.errors, 0)
  return stats
}
async function run() {
  const stats = []
  assert(process.argv.length > 2, 'Supply cast names or run make test')
  for (const name of process.argv.slice(2)) stats.push(await check(name))
  fs.writeFileSync('out/review/checks.json', JSON.stringify(stats, null, 2) + '\n')
}
run()
