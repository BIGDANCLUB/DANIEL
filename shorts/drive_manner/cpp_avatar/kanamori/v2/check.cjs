const assert = require('node:assert/strict')
const fs = require('node:fs')
const validator = require('../.cache/v2/node_modules/gltf-validator')

function read(version, ext) {
  const bytes = fs.readFileSync('out/kanamori_v' + version + '.' + ext)
  assert.equal(bytes.readUInt32LE(), 0x46546c67)
  assert.equal(bytes.readUInt32LE(4), 2)
  assert.equal(bytes.readUInt32LE(8), bytes.length)
  const end = 20 + bytes.readUInt32LE(12)
  const json = JSON.parse(bytes.subarray(20, end))
  function view(id) {
    const v = json.bufferViews[id],
      p = end + 8 + (v.byteOffset ?? 0)
    return bytes.subarray(p, p + v.byteLength)
  }
  const data = (id) => view(json.accessors[id].bufferView)
  const texture = (id) => view(json.images[json.textures[id].source].bufferView)
  return { bytes, json, data, texture }
}
function contract(a, b, ext) {
  const x = a.json,
    y = b.json
  for (const k of ['nodes', 'skins', 'extensions', 'animations', 'extras']) assert.deepEqual(y[k], x[k], k)
  assert.equal(y.skins[0].joints.length, 55)
  assert.ok(a.data(x.skins[0].inverseBindMatrices).equals(b.data(y.skins[0].inverseBindMatrices)))
  assert.equal(y.meshes.length, x.meshes.length)
  const matched = []
  for (const [i, m] of x.meshes.entries()) {
    const n = y.meshes[i]
    assert.equal(m.name, n.name)
    assert.deepEqual(m.extras, n.extras, m.name + ' morph targets')
    assert.deepEqual(m.weights, n.weights)
    const id = parseInt(m.name)
    if (![3, 4].includes(id) && (id < 8 || id > 18)) continue
    assert.equal(n.primitives.length, m.primitives.length)
    for (const [j, p] of m.primitives.entries()) {
      const q = n.primitives[j],
        material = x.materials[p.material]
      assert.deepEqual(y.materials[q.material], material, m.name + ' material')
      const map = material.pbrMetallicRoughness.baseColorTexture
      if (map) assert.ok(a.texture(map.index).equals(b.texture(map.index)), m.name + ' texture')
      assert.ok(a.data(p.indices).equals(b.data(q.indices)), m.name + ' indices')
      assert.deepEqual(Object.keys(p.attributes), Object.keys(q.attributes))
      for (const [attr, index] of Object.entries(p.attributes))
        assert.ok(a.data(index).equals(b.data(q.attributes[attr])), m.name + ' ' + attr)
    }
    matched.push(n.name)
  }
  assert.equal(matched.length, 13)
  if (ext === 'vrm') {
    const vrm = y.extensions.VRMC_vrm
    assert.deepEqual(vrm.meta.authors, ['ざまぁドライブ'])
    assert.equal(vrm.meta.commercialUsage, 'personalProfit')
    for (const [name, bone] of Object.entries(vrm.humanoid.humanBones))
      assert.equal(y.nodes[bone.node].name, name)
    for (const [key, expr] of Object.entries(vrm.expressions.preset)) {
      for (const bind of expr.morphTargetBinds) {
        const mesh = y.meshes[y.nodes[bind.node].mesh]
        const target = mesh.extras.targetNames[bind.index]
        assert.ok(key === target || (key === 'blink' && ['blinkLeft', 'blinkRight'].includes(target)))
        assert.ok(mesh.primitives.every((p) => p.targets.length > bind.index))
      }
    }
  }
  const tone = y.materials.find((m) => m.name.endsWith('skin and goatee'))
  const ramp = tone.extensions.VRMC_materials_mtoon
  assert.equal(ramp.specVersion, '1.0')
  assert.equal(ramp.shadeMultiplyTexture.index, tone.pbrMetallicRoughness.baseColorTexture.index)
  assert.equal(ramp.shadingToonyFactor, 0.994)
  assert.equal(ramp.shadingShiftFactor, 0.733)
  assert.deepEqual(ramp.shadeColorFactor, [0.841, 0.744, 0.782])
  return {
    jointNamesAndRestPose: true,
    joints: 55,
    meshNamesAndMorphTargets: true,
    unchangedMeshes: matched,
    ...(ext === 'vrm' ? { metadataAndBindings: true, springs: true } : {}),
    v1Bytes: a.bytes.length,
    v2Bytes: b.bytes.length,
  }
}
exports.check = async function ({ invoke, save }) {
  const report = {}
  for (const ext of ['vrm', 'glb']) {
    const a = read(1, ext),
      b = read(2, ext)
    const result = await validator.validateBytes(new Uint8Array(b.bytes), { maxIssues: 200 })
    save('validator_' + ext, result)
    const { numErrors, numWarnings } = result.issues
    console.log(ext, numErrors, 'errors', numWarnings, 'warnings')
    assert.equal(numErrors, 0)
    report[ext] = { numErrors, numWarnings, ...contract(a, b, ext) }
  }
  const r = (report.runtime = await invoke('runtimeChecks'))
  const { v1, v2 } = r
  assert.deepEqual(v2.expressions, v1.expressions)
  assert.equal(v2.expressions.length, 17)
  assert.equal(v2.bones, 52)
  assert.equal(v2.springs, 3)
  assert.equal(r.poses.length, 7)
  assert.equal(r.motionFrames, 240)
  assert.ok(Object.values(r.springRadians).every((t) => t > 0))
  assert.ok(v2.mtoon.some((m) => m.name.endsWith('(Outline)') && m.outline === 'screenCoordinates'))
  assert.equal(v2.mtoon.filter((m) => m.toony === 0.994 && m.shift === 0.733).length, 4)
  const { day, reverse } = v2.cheekGreen
  console.log('Cheeks', v2.cheekGreen, r.raw2.cheekGreen)
  assert.ok(reverse[0] > day[0] + 5 && day[1] > reverse[1] + 5)
  for (const key of ['raw2', 'glb2']) {
    const probe = r[key].cheekGreen
    assert.deepEqual(probe.day, probe.reverse)
    assert.ok(probe.day[0] < probe.day[1] - 5)
  }
  save('checks', report)
  console.log('Matched both formats, 7 poses, 240 frames and all controls')
}
exports.time = async function ({ invoke, save, page, tab }) {
  const count = 60,
    warmup = 4
  const result = await invoke('benchmark', count, warmup)
  await page.close()
  result.tests.dm002 = await require('./films.cjs').benchmark(tab, count, warmup)
  for (const [name, r] of Object.entries(result.tests)) {
    for (const key of ['v1', 'v2']) {
      const ms = r[key],
        sorted = [...ms].sort((a, b) => a - b)
      assert.equal(ms.length, count)
      assert.ok(ms.every((t) => Number.isFinite(t) && t > 0))
      const median = (sorted[count / 2 - 1] + sorted[count / 2]) / 2
      const mean = ms.reduce((sum, t) => sum + t, 0) / count
      r[key] = { median: +median.toFixed(2), mean: +mean.toFixed(2), ms }
    }
    r.changePercent = +(100 * (r.v2.median / r.v1.median - 1)).toFixed(2)
    console.log(name, r.v1.median, r.v2.median, r.changePercent + '%')
  }
  save('timing', result)
}
