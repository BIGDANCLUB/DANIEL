const fs = require('node:fs')
const validator = require('../cpp_avatar/staff/.cache/node_modules/gltf-validator')
async function validate() {
  const stats = {}
  for (const n of ['merge', 'driver', 'triangle']) {
    const data = fs.readFileSync('out/' + n + '.glb')
    const { issues } = await validator.validateBytes(data, { maxIssues: 500, writeTimestamp: false })
    const d = JSON.parse(data.subarray(20, 20 + data.readUInt32LE(12)))
    const byNode = {}
    for (const o of d.nodes) {
      if (o.mesh === undefined) continue
      byNode[o.name] = d.meshes[o.mesh].primitives.reduce(
        (total, p) => total + d.accessors[p.indices].count / 3,
        0,
      )
    }
    const triangles = Object.values(byNode).reduce((a, b) => a + b, 0)
    const { numErrors, numWarnings, messages } = issues
    const problems = messages.filter((m) => m.severity <= 1)
    stats[n] = {
      triangles,
      bytes: data.length,
      byNode,
      numErrors,
      numWarnings,
      problems: problems.slice(0, 6),
    }
    console.log(n, triangles, numErrors, 'errors', numWarnings, 'warnings', problems.slice(0, 2))
    if (numErrors || numWarnings) process.exitCode = 1
  }
  fs.writeFileSync('out/stats.json', JSON.stringify(stats, null, 2) + '\n')
}
validate().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
