// A案：紙の駅（three.js + papercraft の harness）を、決まった刻みで1コマずつ書き出す。
// usage: node a_render.cjs 場面 出力フォルダ [only=1,30,60]
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..', '..', '..');
const [scene, out, onlyS = ''] = process.argv.slice(2);
const fps = 30, only = onlyS ? new Set(onlyS.split(',').map(Number)) : null;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };
const srv = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
srv.listen(0, '127.0.0.1', async () => {
  const port = srv.address().port;
  fs.mkdirSync(out, { recursive: true });
  const br = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const pg = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  const msgs = [];
  pg.on('pageerror', (e) => msgs.push('ERR ' + String(e)));
  pg.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') msgs.push(m.text()); });
  await pg.goto(`http://127.0.0.1:${port}/shorts/mamoru/paper/${process.env.PAGE || 'a'}/index.html?size=1080x1920&capture&scene=${scene}&res=${process.env.RES || 1.5}`);
  try { await pg.waitForFunction('window.__papercraft && window.__papercraft.ready', null, { timeout: 600000 }); }
  catch (e) { console.error('not ready', msgs.slice(0, 10)); process.exit(1); }
  const err0 = msgs.filter((m) => m.startsWith('ERR'));
  if (err0.length) { console.error(err0); process.exit(1); }
  const nf = await pg.evaluate(() => window.__sceneNF);
  await pg.evaluate(() => window.__papercraft.restart());
  const canvas = await pg.$('canvas');
  const marks = {};
  for (let i = 1; i <= nf; i++) {
    await pg.evaluate((f) => window.__papercraft.step(1 / f, f), fps);
    marks[i] = await pg.evaluate(() => window.__markers());
    if (only && !only.has(i)) continue;
    await canvas.screenshot({ path: path.join(out, `f_${String(i).padStart(4, '0')}.png`) });
  }
  fs.writeFileSync(path.join(out, 'markers.json'), JSON.stringify(marks));
  const errs = msgs.filter((m) => !/GPU stall|willReadFrequently|GL Driver/.test(m));
  if (errs.length) console.log('page messages:', errs.slice(0, 8));
  await br.close(); srv.close();
});
