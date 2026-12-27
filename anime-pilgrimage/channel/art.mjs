// node channel/art.mjs <folder with the rendered backgrounds>  -> channel/out/*.png (not in git: they contain the manga cover)
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const { chromium } = createRequire('/opt/')('playwright'), D = path.dirname(fileURLToPath(import.meta.url)), T = process.argv[2], SET = process.argv[3];          // third word eva / yn: the thumbnails of film 2 / 3
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u.startsWith('/nm/') ? D + '/../3d/node_modules/' + u.slice(4) : u.startsWith('/th/') ? T + u.slice(3) : D + u; fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': f.endsWith('.css') ? 'text/css' : f.endsWith('.html') ? 'text/html' : undefined || 'application/octet-stream' }); r.end(b); }); }).listen(0);
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 2560, height: 1440 } }); p.on('response', r => r.status() > 399 && console.log(r.status(), r.url()));
await p.goto(`http://127.0.0.1:${srv.address().port}/${SET || 'art'}.html`, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
fs.mkdirSync(D + '/out', { recursive: true }); for (const id of SET ? ['A', 'B', 'C'].map(k => SET + '_' + k) : ['thumb_A', 'thumb_B', 'thumb_C', 'icon', 'icon_B', 'icon_C', 'banner', 'banner_B', 'banner_C']) await p.locator('#' + id).screenshot({ path: `${D}/out/${id}.png` });
await b.close(); srv.close();
