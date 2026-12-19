const { chromium } = require('playwright')
const { pathToFileURL } = require('node:url')
const assert = require('node:assert/strict')
async function verify() {
  const browser = await chromium.launch({
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--enable-unsafe-swiftshader'],
  })
  const failures = []
  try {
    const page = await browser.newPage({ viewport: { width: 1380, height: 880 }, offline: true })
    page.on('pageerror', (e) => failures.push(e.message))
    page.on('console', (m) => {
      if (m.type() === 'error') failures.push(m.text().slice(0, 240))
    })
    page.on('request', (req) => {
      if (/^https?:/.test(req.url())) failures.push('Expected an offline file')
    })
    await page.goto(pathToFileURL('out/v2/preview.html').href)
    await page.waitForSelector('#message', { state: 'hidden', timeout: 90000 })
    await page.screenshot({ path: '.tmp/v2/viewer.png' })
    const select = async (group, key) => {
      const b = page.locator('#' + group + ' [data-key="' + key + '"]')
      await b.click()
      await page.waitForSelector('#' + group + ' [data-key="' + key + '"][aria-pressed="true"]')
    }
    await select('angles', '-34')
    await select('lights', 'cabin')
    await select('moods', '5')
    await page.setViewportSize({ width: 392, height: 844 })
    await page.screenshot({ path: '.tmp/v2/mobile.png', fullPage: true })
    assert.equal(await page.locator('#mood option').count(), 21)
    await page.selectOption('#mood', '13')
    await page.fill('#amount', '65')
    await page.waitForFunction(() => document.getElementById('percent').textContent === '65%')
    for (const k of await page.locator('#posture option').evaluateAll((a) => a.map((e) => e.value))) {
      await page.selectOption('#posture', k)
      await page.evaluate(
        () => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => done()))),
      )
    }
    await select('zoom', 'body')
    await page.selectOption('#posture', 'drive')
    await page.screenshot({ path: '.tmp/v2/body.png', fullPage: true })
    await page.click('#reset')
    await page.waitForSelector('#angles [data-key="0"][aria-pressed="true"]')
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth))
    assert.deepEqual(failures, [])
    console.log('Offline viewer passed desktop and mobile tests')
  } finally {
    await browser.close()
  }
}
verify().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
