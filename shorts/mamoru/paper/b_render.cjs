// B案：紙の水無瀬（three.js）の透明な画を1コマずつ書き出す。
// usage: node b_render.cjs cam_run.json(リポジトリからの相対パス) 出力フォルダ [幅 高さ]
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..', '..', '..');
const [camRel, out, W = '1080', H = '1920'] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.cjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg' };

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
  const pg = await br.newPage({ viewport: { width: +W, height: +H } });
  const msgs = [];
  pg.on('pageerror', (e) => msgs.push(String(e)));
  pg.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') msgs.push(m.text()); });
  await pg.goto(`http://127.0.0.1:${port}/shorts/mamoru/paper/b_overlay.html?cam=/${camRel}&w=${W}&h=${H}`);
  await pg.waitForFunction('window.ready === true || window.error', null, { timeout: 180000 });
  const err = await pg.evaluate('window.error || null');
  if (err) { console.error(err, msgs); process.exit(1); }
  const nf = JSON.parse(fs.readFileSync(path.join(ROOT, camRel))).nf;
  for (let i = 0; i < nf; i++) {
    const url = await pg.evaluate((k) => window.frame(k), i);
    fs.writeFileSync(path.join(out, `ov_${String(i + 1).padStart(4, '0')}.png`), Buffer.from(url.split(',')[1], 'base64'));
  }
  if (msgs.length) console.log('page messages:', msgs.slice(0, 6));
  await br.close();
  srv.close();
});
