const fs = require('node:fs')
const validator = require('../staff/.cache/node_modules/gltf-validator')
async function check() {
  fs.mkdirSync('../../merge3d/out/luxury', { recursive: true })
  for (const file of ['out/kowamote_v1.vrm', 'out/kowamote_v1.glb', '../../merge3d/out/luxury_sedan.glb']) {
    const data = fs.readFileSync(file)
    const report = await validator.validateBytes(data, { maxIssues: 1000, writeTimestamp: false })
    const { numErrors, numWarnings, messages } = report.issues
    const output = file.includes('luxury')
      ? '../../merge3d/out/luxury/validator.json'
      : 'out/validator_' + file.slice(-3) + '.json'
    fs.writeFileSync(output, JSON.stringify(report, null, 2) + '\n')
    console.log(
      file,
      numErrors,
      'errors',
      numWarnings,
      'warnings',
      messages.filter((m) => m.severity <= 1).slice(0, 2),
    )
    if (numErrors) process.exitCode = 1
  }
}
check().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
