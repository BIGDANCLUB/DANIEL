const fs = require('node:fs')
const path = require('node:path')
const { spawn } = require('node:child_process')
const { once } = require('node:events')
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
process.chdir(__dirname)
const tmp = path.resolve('.tmp')
fs.mkdirSync(tmp, { recursive: true })
process.env.TMPDIR = tmp

async function review() {
  const server = spawn('python3', ['serve.py', '0'], { stdio: ['ignore', 'pipe', 'inherit'] })
  let browser
  try {
    const [line] = await once(server.stdout, 'data')
    const url = String(line).trim()
    browser = await chromium.launch({
      args: [
        '--no-sandbox',
        '--disable-gpu-watchdog',
        '--enable-unsafe-swiftshader',
        '--disable-dev-shm-usage',
        '--disable-gpu-shader-disk-cache',
      ],
      env: {
        ...process.env,
        HOME: tmp,
        XDG_CACHE_HOME: tmp,
        CHROMIUM_WEBGL_RENDERER: 'lavapipe',
        CHROMIUM_LAVAPIPE_THREADS: '2',
        LP_NUM_THREADS: '2',
      },
    })
    const page = await browser.newPage({ viewport: { width: 1190, height: 850 } })
    const errors = []
    page.on('pageerror', (e) => errors.push(e.message))
    page.on('response', (r) => {
      if (r.status() >= 400 && !r.url().endsWith('favicon.ico')) errors.push(r.url())
    })
    await page.goto(url, { waitUntil: 'domcontentloaded' })
    await page.waitForFunction(() => document.getElementById('movie').readyState >= 2)
    assert.equal(await page.locator('#shots button').count(), 27)
    const shot = async (n) => page.screenshot({ path: '.tmp/view-' + n + '.jpg', quality: 90 })
    await page.locator('#shots button').nth(13).click()
    await page.waitForFunction(() => !document.getElementById('movie').seeking)
    assert.equal(await page.textContent('#now'), '#13')
    await shot('movie')
    await page.click('#next')
    assert.equal(await page.getAttribute('#still', 'href'), 'out/views/stop.jpg')
    const response = await page.request.get(new URL('out/views/stop.jpg', page.url()).href)
    assert.equal(response.headers()['content-type'], 'image/jpeg')
    await response.dispose()
    await page.click('#liveMode')
    await page.waitForFunction(() => document.querySelector('#pos').textContent.includes('-16.0'), null, {
      timeout: 90000,
    })
    await page.click('#forward')
    await shot('road')
    await page.locator('#shots button').nth(7).click()
    await page.click('#next')
    if (process.argv.includes('--mobs')) {
      await page.check('#mobs')
      await page.waitForFunction(() => document.querySelector('#status').textContent === '', null, {
        timeout: 90000,
      })
      await shot('mob')
    }
    await page.click('#videoMode')
    await page.setViewportSize({ width: 390, height: 820 })
    assert.ok(await page.locator('#movie').isVisible())
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), 390)
    await shot('phone')
    assert.deepEqual(errors, [])
    console.log('MP4 and 3D controls checked, 27 script entries')
  } finally {
    if (browser) await browser.close()
    server.kill()
  }
}
review().catch((e) => {
  console.error(e)
  process.exitCode = 1
})
