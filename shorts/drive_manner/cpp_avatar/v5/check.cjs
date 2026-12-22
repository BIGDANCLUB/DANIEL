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
  for (const key of ['nodes', 'skins', 'extras']) same(x[key], y[key], key)
  assert.equal(y.skins[0].joints.length, 73)
  assert.ok(a.data(x.skins[0].inverseBindMatrices).equals(b.data(y.skins[0].inverseBindMatrices)))
  assert.equal(x.meshes.length, y.meshes.length)
  assert.ok(b.bytes.length <= a.bytes.length * 1.5, 'Size target')
  const extent = (json) => {
    let lo = Infinity,
      hi = -Infinity
    for (const m of json.meshes)
      for (const p of m.primitives) {
        const a = json.accessors[p.attributes.POSITION]
        lo = Math.min(lo, a.min[1])
        hi = Math.max(hi, a.max[1])
      }
    return { lo, hi, height: hi - lo }
  }
  const oldBounds = extent(x),
    bounds = extent(y)
  assert.ok(Math.abs(bounds.height - oldBounds.height) < 0.0001, 'Different height')
  let channels = 0,
    matchedMorphSamples = 0
  for (const [i, mesh] of x.meshes.entries()) {
    const other = y.meshes[i]
    assert.equal(other.name, mesh.name)
    const keys = other.extras?.targetNames ?? []
    for (const k of mesh.extras?.targetNames ?? []) assert.ok(keys.includes(k), mesh.name + ' ' + k)
    for (const p of other.primitives) assert.equal(p.targets?.length ?? 0, keys.length)
  }
  if (ext === 'glb') {
    assert.equal(y.animations.length, 11)
    for (const [i, animation] of y.animations.entries()) {
      const original = x.animations[i]
      same(animation.name, original.name, 'animation name')
      // Added mouth and jaw keys can change the width of the animation
      // sampler. Match each original channel by node, path and morph name.
      for (const c of original.channels) {
        const d = animation.channels.find(
          (q) => q.target.node === c.target.node && q.target.path === c.target.path,
        )
        assert.ok(d, 'Lost channel ' + animation.name)
        const old = original.samplers[c.sampler],
          fresh = animation.samplers[d.sampler]
        assert.equal(old.interpolation, fresh.interpolation)
        assert.ok(a.data(old.input).equals(b.data(fresh.input)))
        const av = a.data(old.output),
          bv = b.data(fresh.output)
        if (c.target.path !== 'weights') assert.ok(av.equals(bv), animation.name)
        else {
          const names = (file) => file.meshes[file.nodes[c.target.node].mesh].extras.targetNames
          const k = names(x),
            n = names(y)
          const frames = x.accessors[old.input].count
          for (let f = 0; f < frames; f++)
            for (let j = 0; j < k.length; j++) {
              const value = bv.readFloatLE((f * n.length + n.indexOf(k[j])) * 4)
              assert.equal(value, av.readFloatLE((f * k.length + j) * 4))
              matchedMorphSamples++
            }
        }
        channels++
      }
    }
  } else {
    const base = x.extensions.VRMC_vrm
    same(x.extensions.VRMC_springBone, y.extensions.VRMC_springBone, 'spring setup')
    const vrm = y.extensions.VRMC_vrm
    for (const k of ['specVersion', 'meta', 'humanoid', 'firstPerson', 'lookAt']) same(base[k], vrm[k], k)
    for (const group of ['custom', 'preset'])
      for (const name of Object.keys(base.expressions[group])) {
        const existing = base.expressions[group][name],
          updated = vrm.expressions[group][name]
        assert.ok(updated, 'Missing ' + name)
        for (const k of ['overrideBlink', 'overrideMouth', 'overrideLookAt', 'isBinary'])
          assert.equal(existing[k], updated[k])
        for (const bind of existing.morphTargetBinds) {
          assert.ok(updated.morphTargetBinds.some((b) => b.node === bind.node && b.weight === bind.weight))
        }
      }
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
  const mtoon = y.materials.find((m) => m.name.includes('complexion'))
  const tone = mtoon.extensions.VRMC_materials_mtoon
  assert.equal(tone.specVersion, '1.0')
  assert.equal(tone.shadeMultiplyTexture.index, mtoon.pbrMetallicRoughness.baseColorTexture.index)
  assert.ok(tone.shadingToonyFactor > 0.9 && tone.shadingToonyFactor <= 1)
  assert.ok(tone.shadingShiftFactor >= -1 && tone.shadingShiftFactor <= 1)
  return {
    jointNamesAndRestPose: true,
    joints: 73,
    meshNamesAndMorphTargets: true,
    bounds,
    oldBounds,
    ...(ext === 'glb'
      ? { matchedAnimationSamplers: channels, matchedMorphSamples }
      : { metadataAndBindings: true, springs: true, performance: true }),
    v4Bytes: a.bytes.length,
    v5Bytes: b.bytes.length,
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
      for (const key of ['v4', 'v5']) {
        const ms = r[key],
          sorted = [...ms].sort((a, b) => a - b)
        assert.equal(ms.length, count)
        assert.ok(ms.every((t) => Number.isFinite(t) && t > 0))
        const median = (sorted[count / 2 - 1] + sorted[count / 2]) / 2
        const mean = ms.reduce((sum, t) => sum + t, 0) / count
        r[key] = { median: +median.toFixed(2), mean: +mean.toFixed(2), ms }
      }
      r.changePercent = +(100 * (r.v5.median / r.v4.median - 1)).toFixed(2)
      console.log(light, r.v4.median, r.v5.median, r.changePercent + '%')
    }
    save('timing', result)
    return
  }
  const validator = require('../' + lib + 'gltf-validator')
  const report = {}
  for (const ext of ['vrm', 'glb']) {
    const a = asset(4, ext),
      b = asset(5, ext)
    const result = await validator.validateBytes(new Uint8Array(b.bytes), { maxIssues: 200 })
    save('validator_' + ext, result)
    const { numErrors, numWarnings } = result.issues
    console.log(ext, numErrors, 'errors', numWarnings, 'warnings')
    assert.equal(numErrors, 0)
    report[ext] = { numErrors, numWarnings, ...contract(a, b, ext) }
  }
  report.runtime = await invoke('runtimeChecks')
  const { v5, v4 } = report.runtime
  for (const name of [...v4.expressions, 'smile', 'closedSmile', 'openSmile', 'scream', 'worried', 'grin'])
    assert.ok(v5.expressions.includes(name), name)
  same(v4.takes, v5.takes, 'three-vrm takes')
  assert.equal(v4.springs, v5.springs)
  assert.equal(v4.bones, v5.bones)
  assert.equal(v5.bones, 52)
  assert.equal(v5.expressions.length, 30)
  assert.ok(v5.mtoon.some((m) => m.name.includes('complexion') && m.toony > 0.9))
  assert.ok(v5.mtoon.some((m) => m.name.endsWith('(Outline)') && m.outline === 'screenCoordinates'))
  const { day, reverse } = v5.cheekGreen
  assert.ok(
    reverse[0] > day[0] + 5 && day[1] > reverse[1] + 5,
    'cheek shadow did not cross the face ' + [day, reverse],
  )
  for (const key of ['raw5', 'glb5']) {
    const color = report.runtime[key].cheekGreen
    same(color.day, color.reverse, 'fixed fallback shadow')
    assert.ok(color.day[0] < color.day[1] - 5)
  }
  assert.ok(report.runtime.springMotion > 0)
  const radians = Object.values(report.runtime.walkMotionRad)
  assert.equal(radians.length, 21)
  assert.ok(
    radians.every((r) => r > 0.0001),
    'Stationary joint on Walk',
  )
  assert.ok(v5.mtoon.some((m) => m.name.endsWith('raven satin')))
  const checks = await invoke('fit', 'fit5')
  save('belt_poses', checks)
  for (const [pose, meshes] of Object.entries(checks)) {
    for (const [name, r] of Object.entries(meshes)) {
      assert.equal(r.intersections, 0, pose + ' / ' + name + ' crosses shoulder strap')
    }
  }
  assert.equal(report.runtime.samples, 734)
  save('checks', report)
  console.log('Runtime and v4 data checks OK', report.runtime.samples, 'animation frames per format')
}
