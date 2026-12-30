// Validate the actual embedded buffers and the animator-facing names, without a server.
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const validator = require('../cpp_avatar/staff/.cache/node_modules/gltf-validator')
process.chdir(__dirname)
const names = {
  room: ['Stand', 'Mic', 'MicTip', 'OnAir'],
  speaker: ['Horn'],
  donuts: ['Box', 'Bitten', 'Dropped'],
  tag: ['Tag'],
  houses: [1, 2, 3, 4].flatMap((i) => ['Win' + i, 'Sit' + i]),
  ticket: ['Ticket'],
}
async function main() {
  let total = 0
  for (const [key, required] of Object.entries(names)) {
    const b = fs.readFileSync(path.join('out', key + '.glb'))
    const report = await validator.validateBytes(b, { uri: key + '.glb', maxIssues: 500 })
    const { numErrors, numWarnings, numInfos, messages } = report.issues
    const doc = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)))
    const bytes = (doc.images || []).reduce((sum, i) => sum + doc.bufferViews[i.bufferView].byteLength, 0)
    total += bytes
    const triangles = doc.nodes.reduce(
      (s, n) =>
        s +
        (n.mesh == null
          ? 0
          : doc.meshes[n.mesh].primitives.reduce((a, p) => a + doc.accessors[p.indices].count / 3, 0)),
      0,
    )
    console.log(
      key,
      b.length,
      'bytes,',
      bytes,
      'images,',
      triangles,
      'triangles,',
      numErrors,
      'errors,',
      numWarnings,
      'warnings,',
      numInfos,
      'info',
    )
    if (numErrors + numWarnings) {
      console.error(messages.filter((m) => m.severity < 2).slice(0, 4))
      process.exitCode = 1
    }
    assert.ok(b.length <= 12000000)
    assert.ok(doc.materials.every((m) => m.name))
    for (const name of required) assert.equal(doc.nodes.filter((n) => n.name === name).length, 1, name)
    for (const node of doc.nodes) {
      if (/^(Stand|Sit\d|MicTip)$/.test(node.name)) assert.equal(node.mesh, undefined)
    }
    if (key === 'donuts')
      assert.equal(
        doc.nodes.find((n) => n.name === 'Bitten').mesh,
        doc.nodes.find((n) => n.name === 'Dropped').mesh,
      )
  }
  assert.ok(total <= 25000000)
  console.log(total, 'bytes of embedded textures in total')
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
