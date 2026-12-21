const fs = require('node:fs')
const path = require('node:path')
const zlib = require('node:zlib')
const lib = require('./dependencies.cjs')
const app = require(lib + '/esbuild').buildSync({
  entryPoints: ['viewer.mjs'],
  bundle: true,
  nodePaths: [lib],
  platform: 'browser',
  target: 'es2022',
  format: 'iife',
  minify: true,
  write: false,
  legalComments: 'inline',
}).outputFiles[0].text
const read = (file) => fs.readFileSync(file, 'utf8')
const embed = (file) => zlib.gzipSync(fs.readFileSync(file), { level: 6 }).toString('base64')
const notices = ['three', '@pixiv/three-vrm']
  .map((name) => name + '\n\n' + read(path.join(lib, name, 'LICENSE')))
  .join('\n\n')
const doc = read('viewer.html')
  .replace('__NOTICES__', () => notices.replaceAll('&', '&amp;').replaceAll('<', '&lt;'))
  .replace('__APP__', () => app.replace(/<\/script/gi, '<\\/script'))
  .replace('__ACTOR__', () => embed('out/galmom_v1.vrm'))
  .replace('__CAR__', () => embed('../../wagon3d/out/galmom_wagon.glb'))
fs.writeFileSync('out/galmom_viewer.html', doc)
console.log('Local viewer in out/galmom_viewer.html', Buffer.byteLength(doc), 'bytes')
