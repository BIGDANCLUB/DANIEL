const fs = require('node:fs')
const { execFileSync } = require('node:child_process')
const maxBuffer = 32 * 1024 * 1024
function png(source, path, args = []) {
  const read = typeof source === 'string' ? source : 'png:-'
  const input = typeof source === 'string' ? undefined : source
  execFileSync('convert', [read, ...args, '-alpha', 'off', '-strip', '-depth', '8', 'PNG24:' + path], {
    input,
    maxBuffer,
  })
  const bytes = fs.statSync(path).size
  if (bytes > 6000000) throw Error(path + ' が6MBを超えました。')
  console.log(path, bytes)
}
module.exports = png
