const assert = require('node:assert/strict')
const { chromium } = require('playwright')
const { pathToFileURL } = require('node:url')
async function run() {
  const browser = await chromium.launch({
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu-watchdog', '--enable-unsafe-swiftshader'],
  })
  try {
    const page = await browser.newPage({ viewport: { width: 1240, height: 870 } })
    const errors = []
    page.on('pageerror', (e) => {
      errors.push(e.message)
      console.error(e.message)
    })
    page.on('request', (req) => {
      if (/^https?:/.test(req.url())) errors.push('Unexpected network request')
    })
    await page.goto(pathToFileURL('out/galmom_viewer.html').href)
    const shot = (name) => page.waitForSelector('canvas[data-shot="' + name + '"]')
    const snap = (name) => page.screenshot({ path: '.tmp/preview-' + name + '.jpg', quality: 92 })
    await shot('Stand')
    await snap('stand')
    await page.click('[data-key="face"]')
    await page.selectOption('#mood', 'rant')
    await page.waitForTimeout(320)
    await snap('face')
    for (const name of ['Window', 'Drive', 'ExitCar', 'Point', 'Rant', 'Phone', 'FoldArms']) {
      await page.click('[data-key="' + name + '"]')
      await shot(name)
      if (name === 'Window' || name === 'Drive') await snap(name)
    }
    const frame = Number(await page.locator('canvas').getAttribute('data-frame'))
    await page.click('#prev')
    await page.waitForSelector('canvas[data-frame="' + (frame - 1) + '"]')
    const at = await page.inputValue('#time')
    await page.click('#next')
    await page.waitForSelector('canvas[data-frame="' + frame + '"]')
    const after = await page.inputValue('#time')
    assert(Math.abs(after - at - 1 / 30) < 0.001)
    await page.click('#play')
    await page.waitForFunction((min) => Number(document.querySelector('canvas').dataset.frame) > min, frame)
    await page.click('#play')
    await page.click('#reset')
    await shot('Stand')
    await page.setViewportSize({ width: 390, height: 844 })
    await page.waitForTimeout(500)
    assert(await page.evaluate(() => document.documentElement.scrollWidth === innerWidth))
    await snap('mobile')
    assert.deepEqual(errors, [])
    console.log('Offline preview, all seven takes, expressions, step, playback, mobile layout OK')
  } finally {
    await browser.close()
  }
}
run().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
