// Turn survey_*.json footprints into building meshes (grouped by 250 m cell and material slot) for the web renderer.
//   node bake.mjs        -> build/city.bin + build/city.json
import fs from 'node:fs';
import * as THREE from 'three';
import { createBuilder } from './web/models/building.js';
import { buildSurfaces } from './web/models/surfaces.js';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
const OUT = process.env.FILM ? pathToFileURL(path.resolve(process.env.FILM, 'build') + '/') : new URL('./build/', import.meta.url), C = 250;
const CFG = process.env.FILM ? JSON.parse(fs.readFileSync(path.resolve(process.env.FILM, 'bake.json'))) : {};       // { areas, focus } of the film
const lin = v => (v / 255 <= 0.04045 ? v / 255 / 12.92 : ((v / 255 + 0.055) / 1.055) ** 2.4);
// mean linear albedo of each roof texture, so that texture x tint = the colour measured in the aerial photo
const S = buildSurfaces({ size: 128 }), mean = {};
for (const k of ['kawara', 'slate', 'metalRoof', 'flatRoof', 'plaster', 'siding', 'wallTile', 'concrete']) { const d = S[k].map.image.data; let a = 0; for (let i = 0; i < d.length; i += 4) a += (lin(d[i]) + lin(d[i + 1]) + lin(d[i + 2])) / 3; mean[k] = a / (d.length / 4); }
const FOCUS = CFG.focus || [[1098, 340, 170, 560], [1224, 150, 0, 420], [-4160, -8780, 120, 480], [-1700, -480, 0, 520]];   // x, z, near radius, middle radius
const groups = new Map(); let n = [0, 0, 0], t0 = Date.now();
for (const f of CFG.areas || ['cross', 'gym', 'rest']) {
  const { buildings } = JSON.parse(fs.readFileSync(new URL(`survey_${f}.json`, OUT)));
  for (const b of buildings) {
    const cx = b.ring.reduce((s, p) => s + p[0], 0) / b.ring.length, cz = b.ring.reduce((s, p) => s + p[1], 0) / b.ring.length;
    let lod = 2; for (const [x, z, a, m] of FOCUS) { const d = Math.hypot(cx - x, cz - z); lod = Math.min(lod, d < a ? 0 : d < m ? 1 : 2); }
    const seed = Math.abs(Math.round(cx * 13.7 + cz * 91.3)) >>> 0, h = b.eave - b.ground;
    if ((CFG.skip || []).some(([x, z, r]) => Math.hypot(cx - x, cz - z) < r)) continue;
    const big = b.type === 'flat' && b.area > 260 && h > 5.5, school = Math.hypot(cx - 1224, cz - 150) < 130 && b.area > 400 || Math.hypot(cx - 1010, cz - 300) < 95 && b.area > 700;
    const kind = school ? 'school' : big || (b.ft === 3102 && b.area > 200) || b.ft === 3103 ? 'apartment' : b.area < 26 ? 'shed' : 'house';
    // long axis of the footprint vs. the fitted ridge direction
    let bx = 0, L = -1; b.ring.forEach((p, i) => { const q = b.ring[(i + 1) % b.ring.length], l = Math.hypot(q[0] - p[0], q[1] - p[1]); if (l > L) { L = l; bx = Math.atan2(q[0] - p[0], -(q[1] - p[1])) * 180 / Math.PI; } });
    const diff = Math.abs(((b.axis - bx) % 180 + 270) % 180 - 90), across = b.type === 'gable' && b.err < 0.3 && diff > 45;
    const c = b.roof.map(lin), m = (c[0] + c[1] + c[2]) / 3, warm = c[0] / Math.max(c[2], 1e-3);
    const slot = b.type === 'flat' || kind === 'apartment' || kind === 'school' ? 'flatRoof' : m > 0.30 ? 'metalRoof' : warm > 1.7 ? 'kawara' : ['kawara', 'slate', 'slate'][seed % 3];
    const lift = 0.92, tint = c.map(v => Math.min(Math.max((m + (v - m) * 1.25) * lift, 0.025) / mean[slot], 3.9));
    let eave = b.eave, ridge = Math.max(b.ridge, b.eave); if (b.type === 'flat') ridge = eave; if (b.type === 'shed') { const a = (eave + ridge) / 2; eave = a - Math.min((ridge - eave) / 2, 0.8); ridge = a + Math.min((ridge - eave) / 2, 0.8); }
    if (eave - b.ground < 2.1) eave = b.ground + 2.1; if (b.type !== 'flat' && ridge < eave + 0.5) ridge = eave + 0.5;
    const key = `${Math.floor(cx / C)}_${Math.floor(cz / C)}_${lod}`; if (!groups.has(key)) groups.set(key, { b: createBuilder(), cx: (Math.floor(cx / C) + .5) * C, cz: (Math.floor(cz / C) + .5) * C, lod, y: b.ground });
    groups.get(key).b.add({ ring: b.ring, ground: b.ground, eave, ridge, kind, seed, lod, roofType: b.type === 'shed' ? 'gable' : b.type, across, roofSlot: slot, roofTint: tint }); n[lod]++;
  }
}
// packed vertex: position 3f, uv 2f, normal 4 x int8, colour 4 x uint8 (tint / 4)
const w = fs.createWriteStream(new URL('city.bin', OUT)), meta = []; let off = 0, tris = 0, bad = 0;
for (const g of groups.values()) for (const { slot, geometry: q } of g.b.finish()) {
  const D = q.attributes.position.data.array, I = q.index.array, nv = D.length / 11;          // interleaved: position 3, normal 3, uv 2, colour 3
  const P = new Float32Array(nv * 3), U = new Float32Array(nv * 2), nn = new Int8Array(nv * 4), cc = new Uint8Array(nv * 4);
  const G = { plaster: 1, siding: 1, wallTile: 1, concrete: 1 }[slot] ? 0.95 / mean[slot] : 1;         // wall tints are final colours: undo the texture's own brightness
  for (let i = 0; i < nv; i++) { const o = i * 11; for (let k = 0; k < 3; k++) { P[i * 3 + k] = D[o + k]; nn[i * 4 + k] = Math.round(D[o + 3 + k] * 127); cc[i * 4 + k] = Math.min(255, Math.round(D[o + 8 + k] * G * 63.75)); if (!Number.isFinite(D[o + k])) bad++; } U[i * 2] = D[o + 6]; U[i * 2 + 1] = D[o + 7]; }
  for (const x of [P, U, nn, cc, new Uint32Array(I)]) w.write(Buffer.from(x.buffer, x.byteOffset, x.byteLength));
  meta.push({ slot, lod: g.lod, c: [g.cx, g.y, g.cz], off, nv, ni: I.length }); off += nv * 28 + I.length * 4; tris += I.length / 3;
}
await new Promise(r => w.end(r)); fs.writeFileSync(new URL('city.json', OUT), JSON.stringify(meta));
console.log(`buildings near/mid/far ${n}, ${(tris / 1e6).toFixed(2)} M triangles, ${(off / 1e6).toFixed(0)} MB, ${meta.length} meshes, bad values ${bad}, ${((Date.now() - t0) / 1000).toFixed(1)} s`);
