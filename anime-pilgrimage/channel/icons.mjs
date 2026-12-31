// node channel/icons.mjs [page, icons] [prefix, icon2] -> channel/out/<prefix>_A.png, _B, _C (800 x 800)
import { createRequire } from 'module'; import path from 'path'; import { fileURLToPath } from 'url';
const PAGE = process.argv[2] || 'icons', N = process.argv[3] || 'icon2';
const { chromium } = createRequire('/opt/')('playwright'), D = path.dirname(fileURLToPath(import.meta.url)), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 800, height: 2500 } });
await p.goto('file://' + D + `/${PAGE}.html`); for (const k of 'ABC') await p.locator(`#${N}_${k}`).screenshot({ path: `${D}/out/${N}_${k}.png` }); await b.close();
