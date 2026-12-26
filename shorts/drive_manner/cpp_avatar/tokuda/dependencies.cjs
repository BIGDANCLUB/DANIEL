// Reuse a matching local installation without writing into other actors' directories.
const path = require('node:path')
const fs = require('node:fs')
const versions = {
  three: '0.180.0',
  '@pixiv/three-vrm': '3.4.2',
  'three-mesh-bvh': '0.9.2',
  'gltf-validator': '2.0.0-dev.3.10',
  esbuild: '0.25.11',
}
const lib = ['.', '../v4', '../v3']
  .map((dir) => path.resolve(__dirname, dir, '.cache/node_modules'))
  .find((dir) =>
    Object.entries(versions).every(([pkg, v]) => {
      const f = path.join(dir, pkg, 'package.json')
      return fs.existsSync(f) && JSON.parse(fs.readFileSync(f)).version === v
    }),
  )
if (!lib) {
  if (require.main !== module) throw Error('Run make deps from cpp_avatar/tokuda first')
  require('node:child_process').execFileSync(
    'npm',
    [
      'install',
      '--prefix',
      '.cache',
      '--cache',
      '.cache/npm',
      '--ignore-scripts',
      '--no-audit',
      '--no-fund',
      ...Object.entries(versions).map(([k, v]) => k + '@' + v),
    ],
    { cwd: __dirname, stdio: 'inherit' },
  )
}
module.exports = lib
