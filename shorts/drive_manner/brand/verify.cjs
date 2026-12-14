const assert = require('node:assert/strict')
const fs = require('node:fs')
const { execFileSync } = require('node:child_process')
process.chdir(__dirname)
function check(file, w, h) {
  const bytes = fs.readFileSync(file)
  assert.equal(bytes.readUInt32BE(0), 0x89504e47, file)
  assert.equal(bytes.readUInt32BE(16), w, file)
  assert.equal(bytes.readUInt32BE(20), h, file)
  assert.ok(bytes.length <= 6000000, file)
}
const rgb = (file) =>
  execFileSync('convert', [file, '-depth', '8', 'rgb:-'], { maxBuffer: 16 * 1024 * 1024 })
for (const id of 'abcd') check('icons/' + id + '.png', 800, 800)
check('icons/compare.png', 1352, 641)
check('banners.png', 1600, 1048)
for (const id of 'abc') {
  const file = (n) => 'banner_' + id + '/' + n + '.png'
  for (const name of ['background', 'safe', 'banner']) check(file(name), 2560, 1440)
  check(file('mobile'), 1546, 423)
  const full = rgb(file('banner')),
    bg = rgb(file('background')),
    mobile = rgb(file('mobile'))
  assert.ok(!full.equals(bg))
  // Compare all pixels outside the safe area. Within it the mobile crop must be exact.
  const expected = Buffer.from(bg)
  for (let y = 0; y < 423; y++) {
    const offset = y * 1546 * 3
    mobile.copy(expected, ((509 + y) * 2560 + 507) * 3, offset, offset + 1546 * 3)
  }
  assert.ok(full.equals(expected), file('mobile'))
  console.log(id.toUpperCase() + ' OK')
}
