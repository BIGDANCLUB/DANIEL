// Standalone, local-only comparison viewer. No server is required by the
// finished file. Keep dependency licences alongside the bundled code.
const fs = require('node:fs'),
  path = require('node:path'),
  { gzipSync } = require('node:zlib')
const lib = path.resolve(require('./deps.cjs'))
const { buildSync } = require(path.join(lib, 'esbuild'))
const { outputFiles } = buildSync({
  entryPoints: ['v5/preview.mjs'],
  nodePaths: [lib],
  bundle: true,
  write: false,
  format: 'iife',
  minify: true,
  legalComments: 'inline',
  charset: 'utf8',
})
let source = fs.readFileSync('v5/preview.html', 'utf8')
for (const version of ['v4', 'v5']) {
  const data = gzipSync(fs.readFileSync('out/minase_' + version + '.vrm'), { level: 6 })
  source = source.replace('@@' + version + '@@', data.toString('base64'))
}
const licenses = ['three', '@pixiv/three-vrm']
  .map((name) => fs.readFileSync(path.join(lib, name, 'LICENSE'), 'utf8'))
  .join('\n')
source = source.replace('@@SCRIPT@@', () =>
  ('/*\n' + licenses + '\n*/\n' + outputFiles[0].text).replaceAll(/<\/script/gi, '<\\/script'),
)
fs.writeFileSync('out/v5/preview.html', source)
