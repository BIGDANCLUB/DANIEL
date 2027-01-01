const fs = require('node:fs')
const path = require('node:path')
const validator = require(
  require.resolve('gltf-validator', {
    paths: [__dirname, path.resolve(__dirname, '../cpp_avatar/.cache/view')],
  }),
)
const bytes = fs.readFileSync(path.join(__dirname, 'out/van_v2.glb'))
validator.validateBytes(new Uint8Array(bytes)).then(({ issues, info }) => {
  console.log({
    bytes: bytes.length,
    triangles: info.totalTriangleCount,
    errors: issues.numErrors,
    warnings: issues.numWarnings,
  })
  if (issues.numErrors || issues.numWarnings || bytes.length > 35000000) {
    console.error(issues.messages.slice(0, 10))
    process.exitCode = 1
  }
})
