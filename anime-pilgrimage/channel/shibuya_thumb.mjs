// node shibuya_thumb.mjs <folder with p_0..2.png>  -> out/shibuya_thumb_A.jpg, _B, _C (1920x1080)
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
const here = path.dirname(new URL(import.meta.url).pathname), roots = { '/b/': process.argv[2], '/p/': here + '/../05-shibuya/3d/private', '/nm/': here + '/../3d/node_modules' }, type = { '.html': 'text/html', '.css': 'text/css', '.png': 'image/png', '.woff2': 'font/woff2', '.woff': 'font/woff' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), k = Object.keys(roots).find(k => u.startsWith(k)), f = k ? path.join(roots[k], u.slice(k.length)) : here + '/shibuya_thumb.html'; fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': type[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1920, height: 3240 } }); await p.goto(`http://localhost:${srv.address().port}/`, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
for (const id of ['A', 'B', 'C']) await (await p.$('#' + id)).screenshot({ path: `${here}/out/shibuya_thumb_${id}.jpg`, quality: 92, type: 'jpeg' });
await b.close(); srv.close();
