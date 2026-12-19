const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')

function load(version, ext) {
  const bytes = fs.readFileSync('out/staff_' + version + '.' + ext)
  assert.equal(bytes.readUInt32LE(0), 0x46546c67)
  assert.equal(bytes.readUInt32LE(4), 2)
  assert.equal(bytes.readUInt32LE(8), bytes.length)
  const end = 20 + bytes.readUInt32LE(12)
  const doc = JSON.parse(bytes.subarray(20, end))
  function view(i) {
    const v = doc.bufferViews[i]
    const start = end + 8 + (v.byteOffset ?? 0)
    return bytes.subarray(start, start + v.byteLength)
  }
  // Each accessor emitted by src/glb.h owns a complete buffer view.
  function accessor(i) {
    const { bufferView, ...properties } = doc.accessors[i]
    return { properties, data: view(bufferView) }
  }
  function texture(i) {
    return view(doc.images[doc.textures[i].source].bufferView)
  }
  return { bytes, doc, accessor, texture }
}
function compareAssets(a, b, ext) {
  const old = a.doc,
    now = b.doc
  // Ignore differences between -0 and 0 in JSON. Compare binary floats
  // exactly, including the bind matrices and all animated weight tracks.
  function same(x, y, label) {
    assert.ok(JSON.stringify(x) === JSON.stringify(y), 'Mismatch in ' + label)
  }
  function equalData(i, j, label) {
    const x = a.accessor(i),
      y = b.accessor(j)
    same(x.properties, y.properties, label + ' properties')
    assert.ok(x.data.equals(y.data), 'Different data for ' + label)
  }
  for (const k of ['scene', 'scenes', 'nodes', 'skins', 'extensions', 'extras']) same(old[k], now[k], k)
  const joints = now.skins[0].joints.map((i) => now.nodes[i].name)
  assert.equal(joints.length, 54)
  equalData(old.skins[0].inverseBindMatrices, now.skins[0].inverseBindMatrices, 'bind matrices')
  const report = {
    v1Bytes: a.bytes.length,
    v2Bytes: b.bytes.length,
    joints,
    matchedRestPose: true,
    unchangedMeshes: [],
  }
  assert.equal(old.meshes.length, now.meshes.length)
  for (const [i, m] of old.meshes.entries()) {
    const n = now.meshes[i]
    assert.equal(m.name, n.name)
    same(m.extras, n.extras, m.name + ' morph names and order')
    same(m.weights, n.weights, m.name + ' initial weights')
    const id = parseInt(m.name)
    if (id !== 3 && (id < 8 || id > 18)) continue
    assert.equal(m.primitives.length, n.primitives.length)
    for (const [j, p] of m.primitives.entries()) {
      const q = n.primitives[j]
      const mat = old.materials[p.material],
        other = now.materials[q.material]
      assert.deepEqual(mat, other)
      const map = mat.pbrMetallicRoughness.baseColorTexture
      if (map) assert.ok(a.texture(map.index).equals(b.texture(map.index)), m.name + ' texture')
      equalData(p.indices, q.indices, m.name + ' indices')
      assert.deepEqual(Object.keys(p.attributes), Object.keys(q.attributes))
      for (const [k, index] of Object.entries(p.attributes))
        equalData(index, q.attributes[k], m.name + ' ' + k)
    }
    report.unchangedMeshes.push(m.name)
  }
  assert.equal(report.unchangedMeshes.length, 12)
  const face = now.materials.find((m) => m.name.endsWith('complexion'))
  const tone = face.extensions.VRMC_materials_mtoon
  assert.equal(tone.shadingShiftFactor, 0.733)
  assert.equal(tone.shadingToonyFactor, 0.994)
  assert.equal(tone.shadeMultiplyTexture.index, face.pbrMetallicRoughness.baseColorTexture.index)
  const jaw = now.materials.find((m) => m.name.endsWith('jaw outline')).extensions.VRMC_materials_mtoon
  assert.equal(jaw.outlineWidthMode, 'screenCoordinates')
  assert.equal(jaw.outlineWidthFactor, 0.00127)
  if (ext === 'vrm') {
    const vrm = now.extensions.VRMC_vrm
    assert.deepEqual(vrm.meta.authors, ['ざまぁドライブ'])
    assert.equal(vrm.meta.commercialUsage, 'personalProfit')
    const human = vrm.humanoid.humanBones
    assert.equal(Object.keys(human).length, 52)
    for (const [name, bone] of Object.entries(human)) assert.equal(now.nodes[bone.node].name, name)
    for (const [name, exp] of Object.entries({ ...vrm.expressions.preset, ...vrm.expressions.custom })) {
      for (const { node, index } of exp.morphTargetBinds) {
        const mesh = now.meshes[now.nodes[node].mesh]
        const target = mesh.extras.targetNames[index]
        assert.ok(target === name || (name === 'blink' && ['blinkLeft', 'blinkRight'].includes(target)))
        assert.ok(mesh.primitives.every((p) => p.targets.length > index))
      }
    }
    const image = now.images[vrm.meta.thumbnailImage]
    assert.ok(image && image.mimeType === 'image/png')
    report.metadata = vrm.meta
    report.matchedExpressionBindings = true
    report.matchedSprings = now.extensions.VRMC_springBone.springs.map((s) => s.name)
    report.matchedTakes = Object.keys(now.extras.staffPerformance.takes)
    assert.equal(report.matchedTakes.length, 7)
  } else {
    assert.equal(now.animations.length, 7)
    report.matchedAnimationSamplers = 0
    for (const [i, anim] of old.animations.entries()) {
      const other = now.animations[i]
      assert.equal(anim.name, other.name)
      same(anim.channels, other.channels, anim.name + ' channels')
      assert.equal(anim.samplers.length, other.samplers.length)
      for (const [j, source] of anim.samplers.entries()) {
        const s = other.samplers[j]
        assert.equal(source.interpolation, s.interpolation)
        equalData(source.input, s.input, anim.name + ' times')
        equalData(source.output, s.output, anim.name + ' values')
        report.matchedAnimationSamplers++
      }
    }
  }
  return report
}

async function timing(invoke, save, page, tab) {
  const warmup = 4
  const result = await invoke('benchmark', 60, warmup)
  await page.close()
  result.tests.dm001 = await require('./films.cjs').benchmark(tab, warmup)
  for (const [name, test] of Object.entries(result.tests)) {
    for (const key of ['v1', 'v2']) {
      const ms = test[key],
        ordered = [...ms].sort((a, b) => a - b)
      assert.equal(ms.length, test.count)
      assert.ok(ms.every((t) => Number.isFinite(t) && t > 0))
      const half = ms.length / 2
      const median = (ordered[half - 1] + ordered[half]) / 2
      const mean = ms.reduce((a, b) => a + b, 0) / ms.length
      test[key] = { median: +median.toFixed(2), mean: +mean.toFixed(2), ms }
    }
    test.changePercent = +(100 * (test.v2.median / test.v1.median - 1)).toFixed(2)
    console.log(name, test.v1.median, test.v2.median, test.changePercent + '%')
  }
  save('timing', result)
}
module.exports = async function ({ mode, lib, invoke, save, page, tab }) {
  if (mode === 'time') return timing(invoke, save, page, tab)
  const validator = require(path.join(lib, 'gltf-validator'))
  const report = { threeVrm: require(path.join(lib, '@pixiv/three-vrm/package.json')).version }
  for (const ext of ['vrm', 'glb']) {
    const a = load('v1', ext),
      b = load('v2', ext)
    const data = await validator.validateBytes(new Uint8Array(b.bytes), { maxIssues: 200 })
    save('validator_' + ext, data)
    const { numErrors, numWarnings } = data.issues
    console.log(ext, numErrors, 'errors', numWarnings, 'warnings')
    assert.equal(numErrors, 0)
    report[ext] = { numErrors, numWarnings, ...compareAssets(a, b, ext) }
  }
  report.runtime = await invoke('runtimeChecks')
  const { v1, v2, glb, samples, ribbonRotationRadians } = report.runtime
  for (const field of ['bones', 'expressions', 'springs', 'takes']) assert.deepEqual(v1[field], v2[field])
  assert.equal(v2.expressions.length, 22)
  assert.equal(v2.springs, 2)
  assert.deepEqual(v2.takes, glb.clips)
  assert.ok(v2.mtoon.filter((m) => m.name.endsWith('complexion') && m.toony === 0.994).length >= 3)
  assert.ok(v2.mtoon.some((m) => m.name.endsWith('(Outline)') && m.outline === 'screenCoordinates'))
  const { day, reverse } = v2.cheekGreen
  console.log('Mean green at cheeks', day, reverse)
  assert.ok(reverse[0] > day[0] + 5 && day[1] > reverse[1] + 5)
  assert.deepEqual(glb.cheekGreen.day, glb.cheekGreen.reverse)
  assert.ok(glb.cheekGreen.day[0] < glb.cheekGreen.day[1] - 5)
  assert.equal(samples, 475)
  assert.ok(ribbonRotationRadians.length === 2 && ribbonRotationRadians.every((angle) => angle > 0.001))
  save('checks', report)
  console.log('Matched v1 rig and actions,', samples, 'frames per format')
}
