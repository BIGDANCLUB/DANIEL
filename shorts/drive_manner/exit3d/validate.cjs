const fs = require('node:fs')
const path = require('node:path')
const validator = require('../cpp_avatar/staff/.cache/node_modules/gltf-validator')
process.chdir(__dirname)
const paths = ['exit', 'mob1_sedan', 'mob2_compact', 'kei_truck', 'gold_watch'].map(
  (key) => 'out/' + key + '.glb',
)
async function check() {
  const stats = {}
  for (const file of process.argv.length > 2 ? process.argv.slice(2) : paths) {
    const data = fs.readFileSync(file)
    const report = await validator.validateBytes(data, {
      uri: path.basename(file),
      maxIssues: 1000,
      writeTimestamp: false,
    })
    const { numErrors, numWarnings, numInfos, messages } = report.issues
    const d = JSON.parse(data.subarray(20, 20 + data.readUInt32LE(12)))
    const triangles = d.nodes.reduce(
      (n, o) =>
        o.mesh == null
          ? n
          : n + d.meshes[o.mesh].primitives.reduce((s, p) => s + d.accessors[p.indices].count / 3, 0),
      0,
    )
    const problems = messages.filter((m) => m.severity <= 1)
    console.log(
      path.basename(file),
      triangles,
      numErrors,
      'errors',
      numWarnings,
      'warnings',
      problems.slice(0, 4),
    )
    stats[path.basename(file)] = {
      validator: report.validatorVersion,
      bytes: data.length,
      triangles,
      numErrors,
      numWarnings,
      numInfos,
      problems,
    }
    if (numErrors || numWarnings) process.exitCode = 1
  }
  if (process.argv.length <= 2)
    fs.writeFileSync('out/validation.json', JSON.stringify(stats, null, 2) + '\n')
}
check().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
