// Exercise the local, network-free DM-004 v2.1 contact sheets and movie.
const { chromium } = require('playwright')
const { pathToFileURL, fileURLToPath } = require('node:url')
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
process.chdir(__dirname)
async function test() {
  fs.mkdirSync('.tmp', { recursive: true })
  const browser = await chromium.launch({ args: ['--no-sandbox'] })
  const reports = []
  try {
    for (const width of [390, 1440]) {
      const page = await browser.newPage({ viewport: { width, height: 890 } })
      const errors = []
      page.on('pageerror', (e) => errors.push(e.message))
      page.on('requestfailed', (r) => {
        if (!r.url().endsWith('.mp4')) errors.push(r.url())
      })
      await page.goto(pathToFileURL(path.resolve('luxury.html')).href)
      await page.evaluate(() => Promise.all(Array.from(document.images, (i) => i.decode())))
      await page.screenshot({ path: '.tmp/luxury-' + width + '.jpg' })
      const links = await page.locator('a').evaluateAll((links) => links.map((a) => a.href))
      for (const link of links) assert(fs.existsSync(fileURLToPath(link)), link)
      const images = await page.evaluate(async () => {
        const seen = new Set()
        for (const button of document.querySelectorAll('figure + .options button')) {
          button.click()
          const section = button.closest('section')
          const img = section.querySelector('img')
          await img.decode()
          if (
            button.getAttribute('aria-pressed') !== 'true' ||
            section.querySelectorAll('[aria-pressed=true]').length !== 1 ||
            img.src !== img.parentElement.href ||
            !img.alt ||
            document.documentElement.scrollWidth > innerWidth
          )
            throw Error('Failed to display ' + img.src)
          seen.add(img.src)
        }
        return seen.size
      })
      assert.equal(images, 42)
      await page.locator('#slow').click()
      assert.equal(await page.locator('video').evaluate((v) => v.playbackRate), 0.5)
      const playable = await page
        .locator('video')
        .evaluate((v) => !!v.canPlayType('video/mp4; codecs="avc1.64001f"'))
      if (playable) {
        for (const frame of [0, 111, 164, 222]) {
          await page.locator('[data-frame="' + frame + '"]').click()
          await page.waitForFunction(
            (time) => {
              const v = document.querySelector('video')
              return !v.paused && !v.seeking && v.currentTime > time && v.currentTime < time + 1
            },
            frame / 24,
            { timeout: 8000 },
          )
          await page.locator('video').evaluate((v) => v.pause())
        }
      }
      assert.deepEqual(errors, [])
      reports.push({ width, images, controls: true, playback: playable })
      await page.close()
    }
  } finally {
    await browser.close()
  }
  console.log(reports)
  fs.writeFileSync('out/luxury/review.json', JSON.stringify(reports, null, 2) + '\n')
}
test().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
