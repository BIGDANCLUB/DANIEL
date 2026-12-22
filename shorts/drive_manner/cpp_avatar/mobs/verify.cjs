const fs = require('node:fs')
const validator = require('../staff/.cache/node_modules/gltf-validator')
async function run() {
  const checks = {}
  for (let i = 1; i <= 3; i++) {
    const file = 'mob' + i + '_v1.vrm'
    const bytes = new Uint8Array(fs.readFileSync('out/' + file))
    const result = await validator.validateBytes(bytes, {
      uri: file,
      format: 'glb',
      writeTimestamp: false,
    })
    const issues = result.issues
    checks[file] = {
      version: result.validatorVersion,
      bytes: bytes.length,
      errors: issues.numErrors,
      warnings: issues.numWarnings,
      infos: issues.numInfos,
      messages: issues.messages.filter((m) => m.severity <= 1),
      infoCodes: [...new Set(issues.messages.filter((m) => m.severity === 2).map((m) => m.code))],
    }
    console.log(file, issues.numErrors, 'errors', issues.numWarnings, 'warnings')
    if (issues.numErrors || issues.numWarnings) {
      console.error(checks[file].messages.slice(0, 4))
      process.exitCode = 1
    }
  }
  fs.writeFileSync('out/validation.json', JSON.stringify(checks, null, 2) + '\n')
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
