// Prefer this build's cache when present. A complete v3 installation is also
// usable from a read-only checkout.
const fs = require('node:fs')
const path = require('node:path')
const expected = {
  three: '0.180.0',
  '@pixiv/three-vrm': '3.4.2',
  'gltf-validator': '2.0.0-dev.3.10',
  esbuild: '0.25.11',
}
const lib = ['v4', 'v3']
  .map((v) => v + '/.cache/node_modules/')
  .find((dir) =>
    Object.entries(expected).every(([name, version]) => {
      const file = path.join(dir, name, 'package.json')
      return fs.existsSync(file) && JSON.parse(fs.readFileSync(file)).version === version
    }),
  )
if (require.main === module) {
  if (!lib)
    require('node:child_process').execFileSync(
      'npm',
      [
        'install',
        '--prefix',
        'v4/.cache',
        '--cache',
        'v4/.cache/npm',
        '--no-audit',
        '--no-fund',
        '--ignore-scripts',
        ...Object.entries(expected).map(([n, v]) => n + '@' + v),
      ],
      { stdio: 'inherit' },
    )
} else if (!lib) throw Error('Run make -f v4/Makefile deps from cpp_avatar')
module.exports = lib
