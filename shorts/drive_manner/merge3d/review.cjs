// Smoke-test the delivered page from disk at phone and desktop widths.
const fs = require('node:fs')
const path = require('node:path')
const { pathToFileURL } = require('node:url')
const assert = require('node:assert/strict')
const { chromium } = require('playwright')
process.chdir(__dirname)
const tmp = path.resolve('.tmp')
fs.mkdirSync(tmp, { recursive: true })
process.env.TMPDIR = tmp
const url = pathToFileURL(path.resolve('out/index.html')).href
async function main() {
  const browser = await chromium.launch({
    args: ['--no-sandbox', '--disable-dev-shm-usage'],
    env: { ...process.env, HOME: tmp },
  })
  const report = []
  try {
    const page = await browser.newPage()
    const errors = []
    page.on('pageerror', (e) => errors.push(e.message))
    for (const width of [390, 1440]) {
      await page.setViewportSize({ width, height: 861 })
      await page.goto(url)
      await page.evaluate(() => Promise.all(Array.from(document.images, (i) => i.decode())))
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width)
      const links = await page.locator('a').evaluateAll((links) => links.map((a) => a.getAttribute('href')))
      for (const file of links) if (!file.startsWith('#')) assert(fs.existsSync(path.join('out', file)), file)
      const stills = new Set(
        await page.locator('.shot img').evaluateAll((imgs) => imgs.map((i) => i.src.split('/').at(-1))),
      )
      const initialImages = stills.size
      for (const v of ['0', '50', '100']) {
        await page.locator('[data-weight="' + v + '"]').click()
        const selection = await page.locator('#pair img').evaluateAll(async (list) => {
          await Promise.all(list.map((i) => i.decode()))
          return list.map((i) => i.src.split('/').at(-1))
        })
        assert.deepEqual(selection, ['dent' + v + '.jpg', 'rear' + v + '.jpg'])
        for (const name of selection) stills.add(name)
      }
      assert.deepEqual([...stills].sort(), fs.readdirSync('out/views').sort())
      await page.locator('[data-speed="0.5"]').click()
      assert.equal(await page.locator('video').evaluate((v) => v.playbackRate), 0.5)
      const canPlay = await page
        .locator('video')
        .evaluate((v) => !!v.canPlayType('video/mp4; codecs="avc1.64001f"'))
      if (canPlay) {
        await page.locator('[data-seek="11.75"]').click()
        await page.waitForFunction(
          () => {
            const v = document.querySelector('video')
            return !v.seeking && v.readyState >= 3 && v.currentTime > 12.55
          },
          null,
          { timeout: 7500 },
        )
        await page.locator('video').evaluate((v) => v.pause())
      }
      await page.evaluate(() => scrollTo(0, 0))
      await page.screenshot({ path: '.tmp/page' + width + '.jpg' })
      report.push({
        width,
        initialImages,
        uniqueStills: stills.size,
        switches: true,
        speed: true,
        mp4Playback: canPlay,
      })
    }
    assert.deepEqual(errors, [])
    console.log(report)
    fs.writeFileSync('out/review.json', JSON.stringify(report, null, 2) + '\n')
  } finally {
    await browser.close()
  }
}
main().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
