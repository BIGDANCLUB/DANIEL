// Exercise the local file:// page without an HTTP server or a network connection.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const { pathToFileURL, fileURLToPath } = require('node:url')
const { chromium } = require('playwright')

process.chdir(__dirname)
fs.mkdirSync('.tmp', { recursive: true })
process.env.TMPDIR = path.resolve('.tmp')
const root = path.resolve('..')
async function test() {
  const { fps, count } = await import('./edit.mjs')
  const browser = await chromium.launch({ args: ['--no-sandbox', '--disable-gpu'] })
  try {
    const page = await browser.newPage({ viewport: { width: 1400, height: 920 }, offline: true })
    const errors = []
    page.on('pageerror', (e) => errors.push(e.message))
    await page.goto(pathToFileURL(path.resolve('out/index.html')).href)
    const files = await page.evaluate(() =>
      [...document.querySelectorAll('a, img, video')].map((node) => node.href || node.src),
    )
    for (const url of files) {
      const file = fileURLToPath(url)
      assert(file.startsWith(root + '/') && fs.existsSync(file), path.basename(file))
    }
    for (const dir of ['out/views', '../wagon3d/out/views']) {
      for (const file of fs.readdirSync(dir).filter((s) => s.endsWith('.jpg'))) {
        assert(files.includes(pathToFileURL(path.resolve(dir, file)).href), file)
      }
    }
    assert(await page.evaluate(() => [...document.images].every((img) => img.naturalWidth >= 1280)))
    await page.waitForFunction(() => [...document.querySelectorAll('video')].every((v) => v.readyState >= 1))
    const movies = await page.evaluate(() =>
      [...document.querySelectorAll('video')].map((v) => [v.id, v.duration, v.videoWidth, v.videoHeight]),
    )
    const lengths = { movie: count / fps, front: 4.75, rear: 5 }
    assert.equal(movies.length, 3)
    for (const [id, duration, w, h] of movies) {
      assert(Math.abs(lengths[id] - duration) < 0.01 && w === 1280 && h === 720, id)
    }
    const buttons = await page.locator('button').count()
    for (const i of [1, 5, 10, buttons - 2, buttons - 1, 0]) {
      const button = page.locator('button').nth(i)
      const t = Number(await button.getAttribute('data-time'))
      await button.click()
      await page.waitForFunction((t) => {
        const v = document.getElementById('movie')
        return !v.seeking && v.readyState >= 2 && Math.abs(v.currentTime - t) < 0.7
      }, t)
      await page.evaluate(() => document.getElementById('movie').pause())
    }
    for (const [w, h] of [
      [1400, 920],
      [390, 844],
    ]) {
      await page.setViewportSize({ width: w, height: h })
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth))
      await page.screenshot({ path: '.tmp/album-' + w + '.jpg', quality: 94 })
    }
    assert.deepEqual(errors, [])
    console.log('Playback, chapters, links and layout passed', movies)
  } finally {
    await browser.close()
  }
}
test().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
