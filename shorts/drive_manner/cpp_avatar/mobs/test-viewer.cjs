const { chromium } = require('playwright')
const { pathToFileURL } = require('node:url')
const assert = require('node:assert/strict')
const fs = require('node:fs')
fs.mkdirSync('.tmp', { recursive: true })
const inspect = process.argv.includes('--screenshots')
async function run() {
  const browser = await chromium.launch({
    args: [
      '--no-sandbox',
      '--disable-dev-shm-usage',
      '--enable-unsafe-swiftshader',
      '--disable-gpu-watchdog',
    ],
  })
  try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 850 }, offline: true })
    const errors = []
    page.on('pageerror', (err) => errors.push(err.message))
    page.on('request', (r) => {
      if (/^https?:/.test(r.url())) errors.push('network request')
    })
    const shot = async (name) => {
      await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))))
      if (inspect) await page.screenshot({ path: '.tmp/' + name + '.jpg', quality: 91 })
    }
    const button = (group, val) => page.locator('#' + group + ' button[value="' + val + '"]')
    await page.goto(pathToFileURL('out/preview.html').href)
    await page.waitForSelector('#loading[hidden]', { state: 'attached', timeout: 30000 })
    await shot('offline')
    await button('face', 'haa').click()
    await shot('off-open')
    assert.equal(await page.locator('#mouth').inputValue(), '1')
    await page.locator('#mouth').fill('0')
    await shot('off-closed')
    assert.equal(await page.locator('#percent').textContent(), '0%')
    await page.locator('#yaw').fill('90')
    await shot('off-side')
    await button('view', 'cabin').click()
    await shot('off-cabin')
    await button('take', 'all').click()
    await page.locator('#seek').fill('0.44')
    await shot('off-12')
    await button('view', 'hand').click()
    await shot('off-hand')
    await page.locator('#play').click()
    await page.waitForFunction(() => document.querySelector('#time').value === '1.50 秒')
    assert.equal(await page.locator('#percent').textContent(), '0%')
    await page.setViewportSize({ width: 390, height: 844 })
    await button('view', 'face').click()
    await button('which', '2').click()
    await button('face', 'normal').click()
    await shot('off-mobile')
    assert.equal(await page.evaluate(() => document.body.scrollWidth), 390)
    assert.deepEqual(errors, [])
    console.log('Offline viewer, pose playback and mobile layout passed.')
  } finally {
    await browser.close()
  }
}
run().catch((err) => {
  console.error(err)
  process.exitCode = 1
})
