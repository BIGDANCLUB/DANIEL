// Offline viewer, following staff/v2. Keep the original GLBs in the user's project.
const fs = require('node:fs')
const path = require('node:path')
const { gzipSync } = require('node:zlib')
const root = path.resolve('../staff/.cache/node_modules')
const { buildSync } = require(path.join(root, 'esbuild'))

function pack(cars) {
  const script = buildSync({
    entryPoints: ['preview.mjs'],
    nodePaths: [root],
    bundle: true,
    minify: true,
    charset: 'utf8',
    write: false,
    legalComments: 'inline',
    format: 'iife',
    // The viewer parses embedded data. No URL is fetched from disk or a server.
    define: { 'import.meta.url': '"about:blank"' },
  }).outputFiles[0].text
  const licences = ['three', '@pixiv/three-vrm']
    .map((name) => fs.readFileSync(path.join(root, name, 'LICENSE'), 'utf8'))
    .join('\n')
  const code = ('/*\n' + licences + '\n*/\n' + script).replaceAll(/<\/script/gi, '<\\/script')
  const compress = (file) => gzipSync(fs.readFileSync(file), { level: 5 }).toString('base64')
  const data = cars.map((car, i) => [
    compress('out/mob' + (i + 1) + '_v1.vrm'),
    compress('../../exit3d/out/' + car + '.glb'),
  ])
  const page = fs
    .readFileSync('preview.html', 'utf8')
    .replace('@@SCRIPT@@', () => code)
    .replace('@@DATA@@', () => JSON.stringify(data))
  fs.writeFileSync('out/preview.html', page)
}
import('./performance.mjs').then(({ cars }) => pack(cars))
