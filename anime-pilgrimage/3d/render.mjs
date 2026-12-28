// Render stills (or frames) of the 3D map with headless Chromium.
//   node render.mjs stills [name-filter]          -> stills/<name>.png
//   node render.mjs at 12.0 26.0                   -> stills/t_12.00.png ...
//   node render.mjs frames 0 56 60 out_dir         -> out_dir/f_000000.png ... (t0 t1 fps dir)
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.css': 'text/css',
  '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2', '.woff': 'font/woff', '.bin': 'application/octet-stream', '.f32': 'application/octet-stream' };
const FILM = process.env.FILM ? path.resolve(process.env.FILM) : ROOT;          // the film's own folder; shared code comes from here
const server = http.createServer((req, res) => {
  const q = decodeURIComponent(req.url.split('?')[0]); let p = path.normalize(path.join(FILM, q));
  if (!fs.existsSync(p) && /^\/(web|node_modules)\//.test(q)) p = path.normalize(path.join(ROOT, q));
  if (!(p.startsWith(FILM + path.sep) || p.startsWith(ROOT + path.sep)) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-webgl'] });
const page = await browser.newPage({ viewport: Object.fromEntries((process.env.VIEW || '1080x1920').split('x').map((v, i) => [['width', 'height'][i], Number(v)])), deviceScaleFactor: 1 });
page.setDefaultTimeout(600000);                                                // a full-quality frame of a dense forest can take over 30 s
page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.log('[page]', m.text().slice(0, 400)); });
let ready = false;
page.on('pageerror', e => { console.log('[pageerror]', String(e).slice(0, 600)); if (!ready) process.exit(1); });
const t0 = Date.now();
if (process.argv[2] === 'model') {
  // node render.mjs model out.png '[{"model":"gym","az":200,"el":35,"dist":160}, ...]'  -> 2-column sheet for inspection
  const views = JSON.parse(process.argv[4]);
  await page.goto(`http://127.0.0.1:${port}/web/viewer.html`);
  await page.waitForFunction(() => window.ready);
  const shots = [];
  for (const v of views) {
    console.log(JSON.stringify(v), JSON.stringify(await page.evaluate(o => window.view(o), v)));
    shots.push(await page.evaluate(() => document.getElementById('c').toDataURL('image/jpeg', 0.9)));
  }
  await page.setContent(`<body style="margin:0;width:2000px;display:flex;flex-wrap:wrap">${shots.map(u => `<img src="${u}" style="width:1000px;height:700px">`).join('')}`);
  await page.setViewportSize({ width: 2000, height: 700 * Math.ceil(shots.length / 2) });
  await page.screenshot({ path: process.argv[3] });
  await browser.close(); server.close(); process.exit(0);
}
const SCALE = process.env.SCALE || '1';
await page.goto(`http://127.0.0.1:${port}/web/index.html?scale=${SCALE}&sub=${process.env.SUB || 4}&layer=${process.env.LAYER || ''}&only=${process.env.ONLY || ''}&look=${process.env.LOOK || ''}&size=${process.env.SIZE || '1080x1920'}&shutter=${process.argv[2] === 'frames' ? process.env.SHUTTER || 0.008 : 0}`);
await page.waitForFunction(() => window.ready || window.initError, null, { timeout: 600000 });
const err = await page.evaluate(() => window.initError);
if (err) { console.log('INIT ERROR', err); await browser.close(); server.close(); process.exit(1); }
console.log('loaded in', ((Date.now() - t0) / 1000).toFixed(1), 's');

ready = true;
const [mode, ...rest] = process.argv.slice(2);
const stage = page.locator('#stage');
async function shot(t, file) {
  const s = Date.now();
  const info = await page.evaluate(tt => window.renderAt(tt), t);
  await stage.screenshot({ path: file, timeout: 300000 });
  console.log(path.basename(file), `t=${t}`, `${info.tris} tris`, `${Date.now() - s} ms`);
}
if (mode === 'prof') await (await import(path.resolve(rest[0]))).default(page);          // node render.mjs prof script.mjs -> run a timing script in the page
else if (mode === 'stills') {
  const list = await page.evaluate(() => window.STILLS);
  fs.mkdirSync(path.join(FILM, 'stills'), { recursive: true });
  for (const [name, t] of list) if (!rest[0] || name.includes(rest[0])) await shot(t, path.join(FILM, 'stills', name + '.png'));
} else if (mode === 'at') {
  // extra camera override for framing tests: node render.mjs at 2.5 '{"x":..}' is done with 'cam'
  for (const t of rest.map(Number)) await shot(t, path.join(FILM, 'stills', `t_${t.toFixed(2)}.png`));
} else if (mode === 'cam') {
  // node render.mjs cam out.png '[{"t":2.3,"cam":{...}}, ...]'  -> small framing tests side by side
  const shots = [];
  for (const v of JSON.parse(rest[1])) {
    shots.push(await page.evaluate(o => { window.CAM = o.cam; window.renderAt(o.t); const u = document.getElementById('c').toDataURL('image/jpeg', 0.9); window.CAM = null; return u; }, v));
  }
  await page.setContent(`<body style="margin:0;display:flex;width:${540 * shots.length}px">${shots.map(u => `<img src="${u}" style="width:540px;height:960px">`).join('')}`);
  await page.setViewportSize({ width: 540 * shots.length, height: 960 });
  await page.screenshot({ path: rest[0] });
} else if (mode === 'pic') {
  // SIZE=2560x1440 LAYER=3d node render.mjs pic out '[{"t":2.3,"cam":{...}}, ...]'  -> out_0.png ...: full-size pictures of any shape (channel art)
  for (const [i, v] of JSON.parse(rest[1]).entries()) {
    const u = await page.evaluate(o => { window.CAM = o.cam || null; window.renderAt(o.t); const u = document.getElementById('c').toDataURL('image/png'); window.CAM = null; return u; }, v);
    fs.writeFileSync(`${rest[0]}_${i}.png`, Buffer.from(u.split(',')[1], 'base64'));
  }
} else if (mode === 'eval') {
  // node render.mjs eval file.js   -> run a snippet in the page (for timing and debugging)
  console.log(JSON.stringify(await page.evaluate(fs.readFileSync(rest[0], 'utf8')), null, 1));
} else if (mode === 'clearance') {
  // node render.mjs clearance 0 56 0.1  -> times when the camera gets within 40 m of a building
  const [a, b, dt] = rest.map(Number);
  const r = await page.evaluate(o => window.clearance(o.a, o.b, o.dt), { a, b, dt });
  console.log(r.length ? r.map(q => q.join(' s: ') + ' m').join('\n') : 'clear: no building within 40 m');
} else if (mode === 'probe') {
  // node render.mjs probe '[{"x":..,"z":..,"heading":..,"pitch":..,"dist":..}, ...]'  -> where key places land on screen
  const cams = JSON.parse(rest[0]);
  const out = await page.evaluate(cams => cams.map(c => {
    window.camTest(c);
    const pts = { X: [1098.2, 378.6], school: [1178, 167], gym: [-4157, -8784], beach: [-1800, -510], enoshima: [-915, 1087, 60], fuji: [-69300, -5600, 0] };
    const r = {}; for (const k in pts) r[k] = window.projectPoint(pts[k][0], pts[k][1], pts[k][2] || 0);
    return r;
  }), cams);
  out.forEach((o, i) => console.log(JSON.stringify(cams[i]), '\n   ', JSON.stringify(o)));
} else if (mode === 'frames') {
  const [a, b, fps, dir] = [Number(rest[0]), Number(rest[1]), Number(rest[2]), rest[3]];
  fs.mkdirSync(dir, { recursive: true });
  const n = Math.round((b - a) * fps), jpg = process.env.LAYER !== 'ui' && (SCALE !== '1' || process.env.JPG), started = Date.now();
  const [s0, s1] = (process.env.SKIP || '0-0').split('-').map(Number);          // seconds to leave out (e.g. while a model is being reworked)
  const [part, parts] = (process.env.PART || '0/1').split('/').map(Number), every = Number(process.env.FIRST || 1);   // FIRST=4: every 4th frame first, for an early look
  const order = [...Array(n).keys()].filter(i => i % every === 0).concat([...Array(n).keys()].filter(i => i % every)).filter((_, k) => k % parts === part);
  // CHUNK=60: workers share the film in runs of 60 frames (whoever is free takes the next run), so shadow maps can be reused from frame to frame
  const chunk = Number(process.env.CHUNK || 0), runs = chunk ? [...Array(Math.ceil(n / chunk)).keys()] : [0];
  for (const run of runs) {
  if (chunk) { try { fs.writeFileSync(path.join(dir, `run_${run}.${process.env.JOB || 'job'}`), '', { flag: 'wx' }); } catch { continue; } }
  for (const i of chunk ? [...Array(chunk).keys()].map(k => run * chunk + k).filter(k => k < n) : order) {
    if (a + i / fps >= s0 && a + i / fps < s1) continue;
    const t = a + i / fps, file = path.join(dir, `f_${String(i).padStart(6, '0')}.${jpg ? 'jpg' : 'png'}`);
    if (fs.existsSync(file)) continue;
    const lost = () => page.evaluate(() => { const c = document.getElementById('c'); if (window.LOST === undefined) { window.LOST = false; c.addEventListener('webglcontextlost', () => { window.LOST = true; }); } return window.LOST; });
    const quit = () => { fs.rmSync(file, { force: true }); console.log(`graphics context lost at frame ${i}: stopping, the lighting would be wrong from here on`); process.exit(3); };
    if (await lost()) quit();
    if ((await page.evaluate(tt => window.renderAt(tt), t))?.skip) continue;          // belongs to a run with another LOOK
    if (process.env.LAYER === 'ui') { await stage.screenshot({ path: file.replace(/jpg$/, 'png'), omitBackground: true }); continue; }
    await stage.screenshot(jpg ? { path: file, type: 'jpeg', quality: Number(process.env.JPG || 88) } : { path: file });
    if (await lost()) quit();          // a context lost while this frame was drawn or saved
    if (process.env.TIMES || i % 60 < 3) console.log(`frame ${i}/${n}  ${((Date.now() - started) / 1000).toFixed(1)} s`);
  }
  }
}
await browser.close();
server.close();
