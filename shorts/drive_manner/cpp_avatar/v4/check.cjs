const assert = require('node:assert/strict')
const fs = require('node:fs')

function asset(version, ext) {
  const file = 'out/minase_v' + version + '.' + ext
  const bytes = fs.readFileSync(file)
  assert.equal(bytes.readUInt32LE(0), 0x46546c67)
  assert.equal(bytes.readUInt32LE(4), 2)
  assert.equal(bytes.readUInt32LE(8), bytes.length)
  const end = 20 + bytes.readUInt32LE(12)
  const json = JSON.parse(bytes.subarray(20, end))
  const view = (id) => {
    const v = json.bufferViews[id],
      p = end + 8 + (v.byteOffset ?? 0)
    return bytes.subarray(p, p + v.byteLength)
  }
  const data = (id) => view(json.accessors[id].bufferView)
  return { bytes, json, data, view }
}
function same(a, b, label) {
  // Compare numeric JSON after writing out -0 as 0 on both sides.
  assert.ok(JSON.stringify(a) === JSON.stringify(b), 'Different ' + label)
}
function contract(a, b, ext) {
  const x = a.json,
    y = b.json
  for (const key of ['nodes', 'skins', 'extensions', 'extras']) same(x[key], y[key], key)
  assert.equal(y.skins[0].joints.length, 73)
  assert.ok(a.data(x.skins[0].inverseBindMatrices).equals(b.data(y.skins[0].inverseBindMatrices)))
  assert.equal(x.meshes.length, y.meshes.length)
  let body = 0,
    channels = 0
  for (const [i, mesh] of x.meshes.entries()) {
    const other = y.meshes[i]
    assert.equal(other.name, mesh.name)
    same(mesh.extras, other.extras, 'morphs on ' + mesh.name)
    const index = parseInt(mesh.name)
    if ((index < 8 || index > 19) && index !== 2 && index !== 3) continue
    assert.equal(mesh.primitives.length, other.primitives.length)
    // Only the colour below the chin may change on part 08.
    for (const [j, p] of mesh.primitives.entries()) {
      const q = other.primitives[j]
      const oldMaterial = x.materials[p.material],
        material = y.materials[q.material]
      assert.deepEqual(oldMaterial, material, 'material on ' + mesh.name)
      const map = material.pbrMetallicRoughness.baseColorTexture
      if (map) {
        const texture = (file) => file.view(file.json.images[file.json.textures[map.index].source].bufferView)
        assert.ok(texture(a).equals(texture(b)), 'texture on ' + mesh.name)
      }
      const equal = (left, right, label) =>
        assert.ok(a.data(left).equals(b.data(right)), mesh.name + ' ' + label)
      equal(p.indices, q.indices, 'indices')
      for (const [name, k] of Object.entries(p.attributes)) {
        if (index === 8 && name === 'COLOR_0' && p.material === 1) continue
        equal(k, q.attributes[name], name)
      }
      for (const [n, t] of (p.targets ?? []).entries()) equal(t.POSITION, q.targets[n].POSITION, 'morph')
    }
    if (index >= 8) body++
  }
  if (ext === 'glb') {
    assert.equal(y.animations.length, 11)
    for (const [i, animation] of y.animations.entries()) {
      const original = x.animations[i]
      same(animation.name, original.name, 'animation name')
      same(animation.channels, original.channels, 'animation channels')
      assert.equal(original.samplers.length, animation.samplers.length)
      for (const [j, s] of animation.samplers.entries()) {
        const source = original.samplers[j]
        same(s.interpolation, source.interpolation, 'interpolation')
        assert.ok(
          a.data(source.input).equals(b.data(s.input)) && a.data(source.output).equals(b.data(s.output)),
          animation.name,
        )
        channels++
      }
    }
  } else {
    const vrm = y.extensions.VRMC_vrm
    for (const [name, bone] of Object.entries(vrm.humanoid.humanBones))
      assert.equal(y.nodes[bone.node].name, name)
    assert.deepEqual(vrm.meta.authors, ['ざまぁドライブ'])
    assert.equal(vrm.meta.commercialUsage, 'personalProfit')
    for (const [name, expr] of Object.entries({ ...vrm.expressions.preset, ...vrm.expressions.custom })) {
      for (const bind of expr.morphTargetBinds) {
        const mesh = y.meshes[y.nodes[bind.node].mesh]
        const target = mesh.extras.targetNames[bind.index]
        assert.ok(target === name || (name === 'blink' && ['blinkLeft', 'blinkRight'].includes(target)))
        assert.ok(mesh.primitives.every((p) => p.targets.length > bind.index))
      }
    }
    assert.equal(Object.keys(y.extras.minasePerformance.takes).length, 11)
  }
  const jaw = y.materials.find((m) => m.name.endsWith('jaw outline')).extensions.VRMC_materials_mtoon
  assert.equal(jaw.outlineWidthMode, 'screenCoordinates')
  assert.ok(jaw.outlineWidthFactor > 0 && jaw.outlineWidthFactor < 0.002)
  const mtoon = y.materials.find((m) => m.extensions.VRMC_materials_mtoon)
  const tone = mtoon.extensions.VRMC_materials_mtoon
  assert.equal(tone.specVersion, '1.0')
  assert.equal(tone.shadeMultiplyTexture.index, mtoon.pbrMetallicRoughness.baseColorTexture.index)
  assert.ok(tone.shadingToonyFactor > 0.9 && tone.shadingToonyFactor <= 1)
  assert.ok(tone.shadingShiftFactor >= -1 && tone.shadingShiftFactor <= 1)
  return {
    jointNamesAndRestPose: true,
    joints: 73,
    meshNamesAndMorphTargets: true,
    matchedBodyMeshes: body,
    ...(ext === 'glb'
      ? { matchedAnimationSamplers: channels }
      : { metadataAndBindings: true, springs: true, performance: true }),
    v3Bytes: a.bytes.length,
    v4Bytes: b.bytes.length,
  }
}
module.exports = async function ({ mode, lib, invoke, save, page, tab }) {
  if (mode === 'time') {
    const count = 60,
      warmup = 4
    const result = await invoke('benchmark', count, warmup)
    await page.close()
    result.tests.dm003 = await require('./films.cjs').benchmark(tab, count, warmup)
    for (const [light, r] of Object.entries(result.tests)) {
      for (const key of ['v3', 'v4']) {
        const ms = r[key],
          sorted = [...ms].sort((a, b) => a - b)
        assert.equal(ms.length, count)
        assert.ok(ms.every((t) => Number.isFinite(t) && t > 0))
        const median = (sorted[count / 2 - 1] + sorted[count / 2]) / 2
        const mean = ms.reduce((sum, t) => sum + t, 0) / count
        r[key] = { median: +median.toFixed(2), mean: +mean.toFixed(2), ms }
      }
      r.changePercent = +(100 * (r.v4.median / r.v3.median - 1)).toFixed(2)
      console.log(light, r.v3.median, r.v4.median, r.changePercent + '%')
    }
    save('timing', result)
    return
  }
  const validator = require('../' + lib + 'gltf-validator')
  const report = {}
  for (const ext of ['vrm', 'glb']) {
    const a = asset(3, ext),
      b = asset(4, ext)
    const result = await validator.validateBytes(new Uint8Array(b.bytes), { maxIssues: 200 })
    save('validator_' + ext, result)
    const { numErrors, numWarnings } = result.issues
    console.log(ext, numErrors, 'errors', numWarnings, 'warnings')
    assert.equal(numErrors, 0)
    report[ext] = { numErrors, numWarnings, ...contract(a, b, ext) }
  }
  report.runtime = await invoke('runtimeChecks')
  const { v4, v3 } = report.runtime
  same(v3.expressions, v4.expressions, 'three-vrm expressions')
  same(v3.takes, v4.takes, 'three-vrm takes')
  assert.equal(v3.springs, v4.springs)
  assert.equal(v3.bones, v4.bones)
  assert.equal(v4.expressions.length, 24)
  assert.ok(v4.mtoon.some((m) => m.name.includes('complexion') && m.toony > 0.9))
  assert.ok(v4.mtoon.some((m) => m.name.endsWith('(Outline)') && m.outline === 'screenCoordinates'))
  const { day, reverse } = v4.cheekGreen
  assert.ok(
    reverse[0] > day[0] + 5 && day[1] > reverse[1] + 5,
    'cheek shadow did not cross the face ' + [day, reverse],
  )
  for (const key of ['raw4', 'glb4']) {
    const color = report.runtime[key].cheekGreen
    same(color.day, color.reverse, 'fixed fallback shadow')
    assert.ok(color.day[0] < color.day[1] - 5)
  }
  assert.ok(report.runtime.springMotion > 0)
  assert.equal(report.runtime.samples, 734)
  save('checks', report)
  console.log('Runtime and v3 data checks OK', report.runtime.samples, 'animation frames per format')
}
