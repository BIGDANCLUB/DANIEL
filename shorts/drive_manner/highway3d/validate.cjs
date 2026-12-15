// Run Khronos glTF Validator and independently recount the stored primitives.
const fs = require('node:fs')
const validation = require('../cpp_avatar/staff/.cache/node_modules/gltf-validator')
const root = '../cpp_avatar/police/out/'
function count(buffer) {
  const doc = JSON.parse(buffer.subarray(20, 20 + buffer.readUInt32LE(12)))
  const nodeCounts = {}
  for (const node of doc.nodes) {
    if (node.mesh === undefined) continue
    nodeCounts[node.name] = doc.meshes[node.mesh].primitives.reduce(
      (n, p) => n + doc.accessors[p.indices].count / 3,
      0,
    )
  }
  return {
    triangles: Object.values(nodeCounts).reduce((a, b) => a + b, 0),
    bytes: buffer.length,
    byNode: nodeCounts,
  }
}

async function main() {
  const result = {},
    police = {}
  const officerOnly = process.argv.includes('--officer')
  const files = officerOnly
    ? []
    : fs
        .readdirSync('out')
        .filter((k) => k.endsWith('.glb'))
        .map((k) => 'out/' + k)
  for (const f of [...files, root + 'police_v1.glb', root + 'police_v1.vrm']) {
    const data = fs.readFileSync(f)
    const report = await validation.validateBytes(new Uint8Array(data), {
      maxIssues: 250,
      writeTimestamp: false,
    })
    const { numErrors, numWarnings, messages } = report.issues
    const errors = messages.filter((m) => m.severity <= 1)
    const stats = count(data)
    const store = f.startsWith(root) ? police : result
    store[f.split('/').at(-1)] = { ...stats, numErrors, numWarnings, errors: errors.slice(0, 8) }
    console.log(f, stats.triangles, numErrors, 'errors', numWarnings, 'warnings', errors[0]?.message ?? '')
    if (numErrors) process.exitCode = 1
  }
  for (const [file, json] of [
    ['out/stats.json', result],
    [root + 'validation.json', police],
  ])
    if (Object.keys(json).length) fs.writeFileSync(file, JSON.stringify(json, null, 2) + '\n')
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
