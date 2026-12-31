// node channel/icons.mjs -> channel/out/icon2_A.png, _B, _C (800 x 800)
import { createRequire } from 'module'; import path from 'path'; import { fileURLToPath } from 'url';
const { chromium } = createRequire('/opt/')('playwright'), D = path.dirname(fileURLToPath(import.meta.url)), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 800, height: 2500 } });
await p.goto('file://' + D + '/icons.html'); for (const k of 'ABC') await p.locator('#icon2_' + k).screenshot({ path: `${D}/out/icon2_${k}.png` }); await b.close();
