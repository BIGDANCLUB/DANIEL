const fs = require('node:fs')
const path = require('node:path')
const validator = require(
  require.resolve('gltf-validator', {
    paths: [__dirname, path.resolve(__dirname, '../cpp_avatar/.cache/view')],
  }),
)
async function main() {
  const list = process.argv.slice(2)
  for (const name of list.length ? list : ['wagon', 'wagon_empty', 'sedan', 'kei_mint', 'kei_yellow']) {
    const bytes = fs.readFileSync(path.join(__dirname, 'out', name + '_v2.glb'))
    const { issues, info } = await validator.validateBytes(new Uint8Array(bytes))
    console.log(
      name,
      bytes.length,
      info.totalTriangleCount,
      'triangles',
      issues.numErrors,
      'errors',
      issues.numWarnings,
      'warnings',
    )
    if (issues.numErrors || issues.numWarnings) {
      console.error(issues.messages.slice(0, 6))
      process.exitCode = 1
    }
  }
}
main()
