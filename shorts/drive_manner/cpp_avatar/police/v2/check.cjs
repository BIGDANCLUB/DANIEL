const fs = require('node:fs')
const assert = require('node:assert/strict')

module.exports = async function ({ mode, lib, tab, page, invoke, save }) {
  if (mode === 'time') {
    const count = 60,
      warmup = 4
    const result = await invoke('benchmark', count, warmup)
    await page.close()
    result.tests.dm003 = await require('./films.cjs').benchmark(tab, count, warmup)
    for (const [name, test] of Object.entries(result.tests)) {
      for (const key of ['v1', 'v2']) {
        const ms = test[key]
        assert.equal(ms.length, count)
        assert.ok(ms.every((t) => Number.isFinite(t) && t > 0))
        const s = [...ms].sort((a, b) => a - b)
        const median = (s[count / 2 - 1] + s[count / 2]) / 2
        const mean = ms.reduce((a, b) => a + b, 0) / count
        test[key] = { median: +median.toFixed(2), mean: +mean.toFixed(2), ms }
      }
      test.changePercent = +(100 * (test.v2.median / test.v1.median - 1)).toFixed(2)
      console.log(name, test.v1.median, test.v2.median, test.changePercent + '%')
    }
    save('timing', result)
    return
  }
  const validator = require(lib + '/gltf-validator')
  const report = {}
  for (const ext of ['vrm', 'glb']) {
    const b = fs.readFileSync('out/police_v2.' + ext)
    const result = await validator.validateBytes(new Uint8Array(b), { maxIssues: 200 })
    save('validator_' + ext, result)
    const { numErrors, numWarnings } = result.issues
    console.log(ext, numErrors, 'errors', numWarnings, 'warnings')
    assert.equal(numErrors, 0)
    report[ext] = { numErrors, numWarnings }
  }
  report.runtime = await invoke('runtime')
  const { v1, v2, raw, glb, framesPerFormat } = report.runtime
  for (const key of ['bones', 'expressions', 'takes', 'springs']) assert.deepEqual(v2[key], v1[key])
  assert.equal(v2.bones.length, 52)
  assert.equal(v2.expressions.length, 22)
  assert.deepEqual(v2.takes, glb.clips)
  assert.equal(framesPerFormat, 533)
  assert.ok(v2.mtoon.some((m) => m.name.includes('complexion') && m.shift === 0.733 && m.toony === 0.994))
  assert.ok(v2.mtoon.some((m) => m.name.endsWith('(Outline)') && m.outline === 'screenCoordinates'))
  const { day, reverse } = v2.cheekGreen
  console.log('Cheeks', day, reverse, '/ unlit', glb.cheekGreen.day)
  assert.ok(reverse[0] > day[0] + 5 && day[1] > reverse[1] + 5)
  for (const item of [raw, glb]) {
    assert.deepEqual(item.cheekGreen.day, item.cheekGreen.reverse)
    assert.ok(item.cheekGreen.day[0] < item.cheekGreen.day[1] - 5)
  }
  save('checks', report)
  console.log('Three.js and three-vrm OK,', framesPerFormat, 'frames per format')
}
