// Standalone, local-only comparison viewer. No server is required by the
// finished file. Keep dependency licences alongside the bundled code.
const fs = require('node:fs'),
  path = require('node:path'),
  { gzipSync } = require('node:zlib')
const lib = path.resolve('.cache/v2/node_modules')
const tool = ['../v4/.cache', '../v3/.cache', '.cache/preview']
  .map((dir) => path.resolve(dir, 'node_modules/esbuild'))
  .find(
    (dir) =>
      fs.existsSync(path.join(dir, 'package.json')) &&
      require(path.join(dir, 'package.json')).version === '0.25.11',
  )
if (!tool)
  require('node:child_process').execFileSync(
    'npm',
    [
      'install',
      '--prefix',
      '.cache/preview',
      '--cache',
      '.cache/npm',
      '--no-audit',
      '--no-fund',
      '--ignore-scripts',
      'esbuild@0.25.11',
    ],
    { stdio: 'inherit' },
  )
const { buildSync } = require(tool ?? '../.cache/preview/node_modules/esbuild')
const { outputFiles } = buildSync({
  entryPoints: ['v2/preview.mjs'],
  nodePaths: [lib],
  bundle: true,
  write: false,
  format: 'iife',
  minify: true,
  legalComments: 'inline',
  charset: 'utf8',
})
let source = fs.readFileSync('v2/preview.html', 'utf8')
for (const version of ['v1', 'v2']) {
  const data = gzipSync(fs.readFileSync('out/kanamori_' + version + '.vrm'), { level: 6 })
  source = source.replace('@@' + version + '@@', data.toString('base64'))
}
source = source.replace('@@POSES@@', () => JSON.stringify(require('../out/poses.json').poses))
const licenses = ['three', '@pixiv/three-vrm']
  .map((name) => fs.readFileSync(path.join(lib, name, 'LICENSE'), 'utf8'))
  .join('\n')
source = source.replace('@@SCRIPT@@', () =>
  ('/*\n' + licenses + '\n*/\n' + outputFiles[0].text).replaceAll(/<\/script/gi, '<\\/script'),
)
fs.writeFileSync('out/v2/preview.html', source)
