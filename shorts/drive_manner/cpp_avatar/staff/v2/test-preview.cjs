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
    await page.waitForSelector('#message', { state: 'hidden', timeout: 60000 })
    await page.screenshot({ path: 'v2/.tmp/viewer.png' })
    const select = async (group, key) => {
      const b = page.locator('#' + group + ' [data-key="' + key + '"]')
      await b.click()
      await page.waitForSelector('#' + group + ' [data-key="' + key + '"][aria-pressed="true"]')
    }
    await select('angles', '-32')
    await select('lights', 'cabin')
    await select('zoom', 'close')
    for (const key of ['smilingEyes', 'bow', 'firm', 'troubled', 'sad']) await select('moods', key)
    await page.setViewportSize({ width: 392, height: 844 })
    await page.screenshot({ path: 'v2/.tmp/mobile.png', fullPage: true })
    for (const k of await page.locator('option').evaluateAll((a) => a.map((e) => e.value))) {
      await page.selectOption('#take', k)
      await page.evaluate(
        () => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => done()))),
      )
    }
    await page.selectOption('#take', 'Window')
    await page.click('#play')
    await page.waitForFunction(() => Number(document.getElementById('frame').value) > 2)
    await page.click('#play')
    await select('zoom', 'body')
    await page.selectOption('#take', 'Place')
    await page.locator('#frame').evaluate((el) => {
      el.value = 48
      el.dispatchEvent(new Event('input'))
    })
    await page.waitForFunction(() => document.getElementById('clock').textContent.startsWith('1.60'))
    await page.screenshot({ path: 'v2/.tmp/service.png', fullPage: true })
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
