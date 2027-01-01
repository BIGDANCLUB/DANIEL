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
async function check(src, dst, report) {
  const a = load(src),
    b = load(dst)
  const x = a.json,
    y = b.json
  for (const d of [x, y]) delete d.extensions.VRMC_vrm.meta.version
  const dataAt = (file, view) => {
    const info = file.json.bufferViews[view]
    const offset = 28 + file.bytes.readUInt32LE(12) + info.byteOffset
    return file.bytes.subarray(offset, offset + info.byteLength)
  }
  for (const [i, img] of x.images.entries())
    if (/Botan|Hishi/.test(img.name))
      assert.deepEqual(dataAt(a, img.bufferView), dataAt(b, y.images[i].bufferView))
  for (const k of [
    'nodes',
    'skins',
    'extensions',
    'scenes',
    'animations',
    'extras',
    'materials',
    'textures',
    'images',
    'meshes',
  ])
    assert.deepEqual(y[k], x[k], k)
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
      if (!/^0[456]|^11 |^14 |^15 /.test(p.name)) {
        same(v.indices, w.indices)
        for (const key of Object.keys(v.attributes)) {
          if (/^\d/.test(p.name) && ['COLOR_0', 'NORMAL', 'TEXCOORD_0'].includes(key)) continue
          same(v.attributes[key], w.attributes[key])
        }
      }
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
    expressions: Object.values(y.extensions.VRMC_vrm.expressions).flatMap(Object.keys),
    deltaArrays,
    errors: issues.numErrors,
    warnings: issues.numWarnings,
    messages: issues.messages.filter((m) => m.severity <= 1).slice(0, 6),
  }
  console.log(stats)
  assert.equal(issues.numErrors, 0)
  fs.writeFileSync('out/review/' + report + '.json', JSON.stringify(stats, null, 2) + '\n')
}
check('../galmom/out/galmom_v1.vrm', 'out/galmom_v2.vrm', 'checks').then(() =>
  check('../kimono_kirara/out/kirara_kimono_v1.vrm', 'out/kirara_kimono_v2.vrm', 'kimono_checks'),
)
