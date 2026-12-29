const fs = require('node:fs')
const path = require('node:path')
const validator = require('../cpp_avatar/staff/.cache/node_modules/gltf-validator')
async function main() {
  const dir = process.argv[2] || 'out'
  const summary = JSON.parse(fs.readFileSync(path.join(dir, 'stats.json')))
  for (const [name, stats] of Object.entries(summary)) {
    const file = fs.readFileSync(path.join(dir, name + '.glb'))
    const result = await validator.validateBytes(new Uint8Array(file), { maxIssues: 30 })
    const { numErrors, numWarnings, messages } = result.issues
    console.log(name, numErrors, 'errors,', numWarnings, 'warnings')
    if (numErrors || numWarnings) console.log(messages.slice(0, 6))
    if (numErrors || result.info.totalTriangleCount !== stats.triangles || file.length !== stats.bytes)
      throw Error('Invalid asset ' + name)
    stats.validation = { numErrors, numWarnings }
  }
  if (process.argv[2]) fs.writeFileSync(path.join(dir, 'stats.json'), JSON.stringify(summary, null, 2) + '\n')
}
main().catch((error) => {
  console.error(error)
  process.exitCode = 1
})
