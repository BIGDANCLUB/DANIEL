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
const staged = process.env.SORIKOMI_PREVIEW === '1'
async function check() {
  const a = load('../kanamori_v3/out/kanamori_v3.vrm'),
    b = load(staged ? '.tmp/preview.vrm' : 'out/sorikomi_v1.vrm')
  const x = a.json,
    y = b.json
  assert.ok(b.bytes.length < 25e6)
  assert.deepEqual(y.nodes.slice(0, 55), x.nodes.slice(0, 55))
  assert.deepEqual(y.skins[0].joints, x.skins[0].joints)
  assert.ok(a.data(x.skins[0].inverseBindMatrices).equals(b.data(y.skins[0].inverseBindMatrices)))
  const orig = x.extensions.VRMC_vrm,
    vrm = y.extensions.VRMC_vrm
  assert.deepEqual(orig.humanoid, vrm.humanoid)
  assert.deepEqual(Object.keys(vrm.expressions.preset).sort(), Object.keys(orig.expressions.preset).sort())
  assert.deepEqual(Object.keys(vrm.expressions.custom).sort(), ['laugh', 'pale', 'smug', 'sweat'])
  for (const m of x.meshes.filter((m) => m.extras?.targetNames?.includes('aa'))) {
    const n = y.meshes.find((n) => n.name === m.name)
    for (const k of m.extras.targetNames) assert.ok(n.extras.targetNames.includes(k))
  }
  assert.deepEqual({ ...orig.meta, name: vrm.meta.name, thumbnailImage: vrm.meta.thumbnailImage }, vrm.meta)
  const bounds = y.meshes.flatMap((m) => m.primitives.map((prim) => y.accessors[prim.attributes.POSITION]))
  const height = Math.max(...bounds.map((a) => a.max[1])) - Math.min(...bounds.map((a) => a.min[1]))
  assert.ok(Math.abs(height - 1.78) < 0.002)
  assert.deepEqual(vrm.meta.authors, ['ざまぁドライブ'])
  assert.equal(vrm.meta.avatarPermission, 'onlyAuthor')
  assert.equal(vrm.meta.commercialUsage, 'personalProfit')
  assert.equal(vrm.meta.allowRedistribution, false)
  const report = await validator.validateBytes(new Uint8Array(b.bytes), { uri: 'sorikomi_v1.vrm' })
  const result = {
    bytes: b.bytes.length,
    heightM: +height.toFixed(5),
    humanBones: Object.keys(vrm.humanoid.humanBones).length,
    joints: y.skins[0].joints.length,
    expressions: [...Object.keys(vrm.expressions.preset), ...Object.keys(vrm.expressions.custom)],
    errors: report.issues.numErrors,
    warnings: report.issues.numWarnings,
    issues: report.issues.messages.filter((m) => m.severity < 2).slice(0, 10),
  }
  console.log(result)
  fs.writeFileSync(
    staged ? '.tmp/checks.json' : 'out/review/checks.json',
    JSON.stringify(result, null, 2) + '\n',
  )
  assert.equal(result.errors, 0)
}
check()
