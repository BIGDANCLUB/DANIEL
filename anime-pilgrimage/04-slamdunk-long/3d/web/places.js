// What stands at the stops: the crossing, train and gymnasium of the first film, and hand-made gymnasiums at Hiratsuka, Hiroshima and Noshiro
// (footprints from the national map; roof heights measured at Hiratsuka, estimated elsewhere), plus the red route line.
import * as THREE from 'three';
import { buildGym } from './models/gym.js';
import { buildCrossing } from './models/crossing.js';
import { buildCar } from './models/train.js';
import { buildStreet } from './models/street.js';
import { buildCars } from './models/cars.js';
import { CURV, curvC } from './look.js';

const adopt = (obj, patch) => { const seen = new Set(); obj.traverse(m => { if (!m.isMesh) return; m.castShadow = m.receiveShadow = true; for (const a of Array.isArray(m.material) ? m.material : [m.material]) if (!seen.has(a) && !a.userData.done) { seen.add(a); a.userData.done = 1; patch(a); } }); return obj; };
// boxes of one material in one draw call: [centre x, y, z, size along, up, across, heading of "along", tilt]
class Kit {
  constructor(std) { this.std = std; this.l = new Map(); this.g = new THREE.Group(); }
  mat(o) { return this.std({ roughness: .85, ...o }); }
  box(m, x, y, z, sx, sy, sz, a = 0, tilt = 0) { (this.l.get(m) || this.l.set(m, []).get(m)).push([x, y, z, sx, sy, sz, a, tilt]); }
  // a bar from p to q (arrays x, y, z)
  bar(m, p, q, w, h = w) { const dx = q[0] - p[0], dy = q[1] - p[1], dz = q[2] - p[2], L = Math.hypot(dx, dz), D = Math.hypot(L, dy); this.box(m, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, (p[2] + q[2]) / 2, D, h, w, -Math.atan2(dz, dx), Math.atan2(dy, L)); }
  done(patch) {
    const b = new THREE.BoxGeometry(1, 1, 1), M = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), P = new THREE.Vector3(), S = new THREE.Vector3();
    for (const [m, l] of this.l) { const o = new THREE.InstancedMesh(b, m, l.length); l.forEach((v, i) => o.setMatrixAt(i, M.compose(P.set(v[0], v[1], v[2]), q.setFromEuler(e.set(0, v[6], v[7], 'YXZ')), S.set(v[3], v[4], v[5])))); o.computeBoundingSphere(); this.g.add(o); }
    return adopt(this.g, patch);
  }
}


// ---------------------------------------------------------------- Shonan: the crossing at Kamakura-Koko-Mae
const CROSSING = { x: 1098.2, z: 378.6 }, RAIL_TOP = 0.363;
let street, paved, enoden, street0;                     // paved: 0.5 m cells covered by hand-made street surfaces, where the photo terrain is drawn lower
const PV = { r: 100, n: 400 };
function streetFirst(groundHeight) {
  const y0 = enoden.at(enoden.nearest(CROSSING.x, CROSSING.z)).y; paved = new Uint8Array(PV.n * PV.n);
  street = buildStreet((x, z) => groundHeight(CROSSING.x + x, CROSSING.z + z) - y0);
  street.traverse(m => {
    if (!m.isMesh || !/asphalt|concrete/.test(m.userData.slot)) return;
    const p = m.geometry.attributes.position, I = m.geometry.index, n = I ? I.count : p.count, g = (k, c) => (I ? I.getX(k) : k);
    for (let k = 0; k < n; k += 3) {
      const [a, b, c] = [0, 1, 2].map(q => { const i = g(k + q); return [p.getX(i), p.getZ(i)]; }), D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); if (Math.abs(D) < 1e-4) continue;
      const lo = q => Math.max(0, Math.floor((Math.min(a[q], b[q], c[q]) + PV.r) * 2)), hi = q => Math.min(PV.n - 1, Math.ceil((Math.max(a[q], b[q], c[q]) + PV.r) * 2));
      for (let j = lo(1); j <= hi(1); j++) for (let i = lo(0); i <= hi(0); i++) {
        const x = (i + .5) / 2 - PV.r, z = (j + .5) / 2 - PV.r, u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (z - a[1])) / D, v = ((b[0] - a[0]) * (z - a[1]) - (x - a[0]) * (b[1] - a[1])) / D;
        if (u >= 0 && v >= 0 && u + v <= 1) paved[j * PV.n + i] = 1;
      }
    }
  });
}
function sink(x, z) {
  const at = (a, b) => { const i = Math.floor((a - CROSSING.x + PV.r) * 2), j = Math.floor((b - CROSSING.z + PV.r) * 2); return i >= 0 && j >= 0 && i < PV.n && j < PV.n && paved[j * PV.n + i]; };
  return at(x, z) && at(x + .6, z) && at(x - .6, z) && at(x, z + .6) && at(x, z - .6) ? 0.5 : at(x, z) ? 0.12 : 0;
}
// The elevation grid has bumps on the track bed; ease it to the smoothed track level (at the crossing, and where the line runs in the street).
function levelTrackBed({ meta: m, heights }, [bx0, bx1, bz0, bz1], r0, r1, ends) {
  const [x0, z0, x1, z1] = m.rect, dx = (x1 - x0) / (m.gw - 1), dz = (z1 - z0) / (m.gh - 1);
  for (let j = Math.max(0, Math.floor((bz0 - z0) / dz)); j <= Math.min(m.gh - 1, (bz1 - z0) / dz); j++)
    for (let i = Math.max(0, Math.floor((bx0 - x0) / dx)); i <= Math.min(m.gw - 1, (bx1 - x0) / dx); i++) {
      const x = x0 + i * dx, z = z0 + j * dz, t = enoden.at(enoden.project(x, z)), d = Math.hypot(t.x - x, t.z - z);
      const k = Math.min(Math.max((d - r0) / (r1 - r0), 0), 1), e = k * k * (3 - 2 * k), side = Math.min(1, (x - bx0) / ends, (bx1 - x) / ends);
      const q = j * m.gw + i; heights[q] += (t.y - heights[q]) * (1 - e) * Math.max(side, 0);
    }
}
const PHOTO_T = 1.95;                                       // film second at which the crossing matches the photo
const STREET_RUN = [-47, -85, 262, 168];                     // the line shares the road between Enoshima and Koshigoe
function buildShonan(ctx) {
  const { scene, groundHeight, patch, std, slots, material, marks } = ctx, ad = o => adopt(o, patch), S0 = enoden.nearest(CROSSING.x, CROSSING.z);
  // Akibadai Gymnasium (modelled from the survey for the first film)
  { const gym = buildGym(), M = { roof: { roughness: .38, metalness: .35 }, glass: slots.glass, wall: { roughness: .85 }, frame: slots.frame };
    gym.traverse(m => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; m.material = patch(std({ vertexColors: true, ...(M[m.userData.slot] || M.roof) }), { vary: m.userData.slot === 'roof' }); } }); const g = ctx.sc.sites.find(s => s.key === 'gym'); gym.position.set(g.x, 34.35, g.z); scene.add(gym); }
  const y0 = enoden.at(S0).y, at = (x, z) => groundHeight(CROSSING.x + x, CROSSING.z + z) - y0, detail = new THREE.Group(), pos = [CROSSING.x, y0 + .05, CROSSING.z]; scene.add(detail);
  const gates = [false, true].map(c => { const k = ad(buildCrossing(at, c)); k.position.set(...pos); detail.add(k); return k; });
  street.traverse(m => { if (m.isMesh && slots[m.userData.slot]) { m.material = material(m.userData.slot); m.castShadow = m.receiveShadow = true; } }); street.position.set(...pos); detail.add(street);
  // plain track continuing the crossing model
  const track = new THREE.Group(), lam = c => std({ color: c }), rail = std({ color: 0x9a918a, roughness: .4, metalness: .6 }); detail.add(track);
  const ribbon = (sa, sb, off, w, y, mat) => { const p = [], idx = [], n = Math.ceil((sb - sa) / 4);
    for (let i = 0; i <= n; i++) { const q = enoden.at(sa + (sb - sa) * i / n), L = Math.hypot(q.dx, q.dz), nx = -q.dz / L, nz = q.dx / L; for (const e of [-1, 1]) p.push(q.x + nx * (off + e * w / 2), q.y + y, q.z + nz * (off + e * w / 2)); if (i < n) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(p.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setIndex(idx); track.add(new THREE.Mesh(g, mat)); };
  const q = [], bed = lam(0x7a6a5e); for (const [a, b] of [[S0 - 700, S0 - 49.5], [S0 + 49.5, S0 + 700]]) { ribbon(a, b, 0, 3.2, .10, bed); for (const o of [-.567, .567]) ribbon(a, b, o, .09, RAIL_TOP, rail); for (let s = a; s < b; s += .62) { const p = enoden.at(s); q.push([p.x, p.y + .16, p.z, Math.atan2(p.dx, p.dz)]); } }
  const sl = new THREE.InstancedMesh(new THREE.BoxGeometry(2.1, .14, .22), lam(0x5a4c42), q.length), M4 = new THREE.Matrix4(); q.forEach((v, i) => sl.setMatrixAt(i, M4.makeRotationY(v[3]).setPosition(v[0], v[1], v[2]))); sl.frustumCulled = false; track.add(sl); 
  // rails set into the road at Koshigoe
  { const a = enoden.nearest(STREET_RUN[0], STREET_RUN[1]), b = enoden.nearest(STREET_RUN[2], STREET_RUN[3]), road = std({ color: 0x55585b, roughness: .95 }), pale = std({ color: 0x8d8b84, roughness: .9 }), line = std({ color: 0xd8d6cc, roughness: .8 }); street0 = [a, b];
    ribbon(a, b, 0, 7.4, .06, road); ribbon(a, b, 0, 2.5, .085, pale); for (const o of [-.567, .567]) ribbon(a, b, o, .1, .11, rail); for (const o of [-3.3, 3.3]) ribbon(a, b, o, .14, .09, line); }
  ad(track);
  // the train
  const train = new THREE.Group(), set = ['rear', 'none', 'none', 'front'].map(cab => { const c = ad(buildCar({ cab, wide: true })); train.add(c); return c; }); scene.add(train);
  const place = s => set.forEach((c, i) => { const k = s + (i - 1.5) * 12.8, a = enoden.at(k - 4.2), b = enoden.at(k + 4.2); c.position.set((a.x + b.x) / 2, (a.y + b.y) / 2 + RAIL_TOP, (a.z + b.z) / 2); c.rotation.set(-Math.atan2(b.y - a.y, 8.4), Math.atan2(b.x - a.x, b.z - a.z), 0, 'YXZ'); });
  // cars on the coast road: two lanes, parallel to the track on its seaward side
  const kit = Object.fromEntries(buildCars().map(k => [k.name, k])), paints = [0xf2f2ee, 0xf2f2ee, 0x1b1d20, 0x9da2a6, 0x5b6066, 0x23344f, 0x7b1f1c, 0xd8cdb4, 0x3d4a44], names = ['kei', 'compact', 'minivan', 'suv', 'sedan', 'kei', 'compact', 'keiTruck', 'van', 'minivan'], R = i => { const v = Math.sin(i * 91.7 + 3.1) * 43758.5453; return v - Math.floor(v); }, cars = [], cg = new THREE.Group(); scene.add(cg);
  for (const k in kit) for (const p of kit[k].parts) patch(p.material);
  for (let i = 0; i < 44; i++) { const c = { name: names[Math.floor(R(i) * names.length)], lane: i % 2 ? 1 : -1, s: (i >> 1) * 38 + R(i + 9) * 20 - 420, v: 10.5 + R(i + 3) * .2, g: new THREE.Group() }, col = paints[Math.floor(R(i + 50) * paints.length)];
    for (const p of kit[c.name].parts) { let m = p.material; if (p.paint) { m = m.clone(); m.color.set(col); patch(m); } const o = new THREE.Mesh(p.geometry, m); o.castShadow = o.receiveShadow = true; c.g.add(o); } cg.add(c.g); cars.push(c); }
  // the photo of the crossing shows a black van and a small red car behind it: two cars are timed to be there
  for (const [i, name, col, s] of [[22, 'minivan', 0x15171a, 3.2], [23, 'compact', 0xb0201e, -6.5]]) { const c = cars[i], g = new THREE.Group(); for (const p of kit[name].parts) { let m = p.material; if (p.paint) { m = m.clone(); m.color.set(col); patch(m); } const o = new THREE.Mesh(p.geometry, m); o.castShadow = o.receiveShadow = true; g.add(o); } cg.remove(c.g); cg.add(g); c.g = g; c.v = 3.2; c.s = s - c.lane * c.v * PHOTO_T; }
  // boards around the crossing, as in the photo (warning display on the signal, notices on the fences)
  { const board = (x, y, z, w, h, face, draw) => { const cv = document.createElement('canvas'); cv.width = 512; cv.height = Math.round(512 * h / w); const g = cv.getContext('2d'), tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 4; document.fonts.load('900 60px "Noto Sans JP"', 'ちゅうい線路内立入禁止').finally(() => { draw(g, cv.width, cv.height); tx.needsUpdate = true; });
      const led = draw === LED, m = std(led ? { color: 0x050505, emissive: 0xffffff, emissiveMap: tx, emissiveIntensity: 1.3, roughness: .5 } : { map: tx, roughness: .6 }), o = new THREE.Mesh(new THREE.BoxGeometry(w, h, .03), m); o.position.set(x, y, z); o.rotation.y = face * Math.PI / 180; ad(o); detail.add(o); };
    const text = (g, s, x, y, px, col, W) => { g.fillStyle = col; g.font = `900 ${px}px "Noto Sans JP"`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, x, y, W); };
    const LED = (g, w, h) => { g.fillStyle = '#000'; g.fillRect(0, 0, w, h); text(g, 'ちゅうい', w / 2, h / 2, h * .62, '#ff8a1c', w * .92); };
    const NO = (g, w, h) => { g.fillStyle = '#f3f1ec'; g.fillRect(0, 0, w, h); const r = w * .27, y = h * .34; g.lineWidth = w * .075; g.strokeStyle = '#c8202a'; g.fillStyle = '#23262a'; g.beginPath(); g.arc(w / 2, y - r * .52, r * .2, 0, 7); g.fill(); g.fillRect(w / 2 - r * .2, y - r * .28, r * .4, r * .95); g.beginPath(); g.arc(w / 2, y, r, 0, 7); g.moveTo(w / 2 - r * .7, y - r * .7); g.lineTo(w / 2 + r * .7, y + r * .7); g.stroke(); text(g, '線路内', w / 2, h * .7, w * .2, '#c8202a', w); text(g, '立入禁止', w / 2, h * .87, w * .2, '#c8202a', w * .92); };
    const NOTE = (g, w, h) => { g.fillStyle = '#f0eee8'; g.fillRect(0, 0, w, h); g.fillStyle = '#c8202a'; g.beginPath(); g.arc(w / 2, h * .28, w * .2, 0, 7); g.fill(); g.fillStyle = '#777'; for (let i = 0; i < 6; i++) g.fillRect(w * .12, h * (.52 + i * .07), w * (i % 3 === 2 ? .5 : .76), h * .025); };
    const GREEN = (g, w, h) => { g.fillStyle = '#c9e265'; g.fillRect(0, 0, w, h); g.fillStyle = '#2b4a22'; for (let i = 0; i < 5; i++) g.fillRect(w * .08, h * (.16 + i * .16), w * (i ? .8 : .5), h * .06); };
    board(1104.63, 12.6, 377.0, .82, .3, 172, LED); board(1105.13, 12.0, 377.3, .5, .68, 175, NOTE); board(1105.13, 11.38, 377.3, .5, .46, 175, NOTE);
    board(1094.9, 11.72, 372.35, .72, .95, 114, NO); board(1094.42, 11.85, 371.32, .9, .52, 114, GREEN); }
  const a0 = enoden.at(S0), a1 = enoden.at(S0 + 20), sg = Math.sign(a1.x - a0.x);
  const placeCars = t => { for (const c of cars) { const L = 836; let s = c.s + c.lane * c.v * t; s = ((s + L / 2) % L + L) % L - L / 2; const p = enoden.at(S0 + sg * s), l = Math.hypot(p.dx, p.dz), ux = sg * p.dx / l, uz = sg * p.dz / l, off = c.lane > 0 ? 11.9 : 6.2, x = p.x - uz * off, z = p.z + ux * off, e = 1.6, dy = groundHeight(x + ux * e, z + uz * e) - groundHeight(x - ux * e, z - uz * e);
    c.g.position.set(x, groundHeight(x, z) + .03, z); c.g.rotation.set(-Math.atan2(dy, 2 * e) * c.lane, Math.atan2(ux * c.lane, uz * c.lane), 0, 'YXZ'); } };
  // three cars behind the train where it runs in the street
  const tail = ['kei', 'sedan', 'minivan'].map((nm, i) => { const g = new THREE.Group(); for (const p of kit[nm].parts) { let m = p.material; if (p.paint) { m = m.clone(); m.color.set(paints[[0, 5, 6][i]]); patch(m); } const o = new THREE.Mesh(p.geometry, m); o.castShadow = o.receiveShadow = true; g.add(o); } scene.add(g); return g; });
  const placeTail = s => { const on = s != null && s > -1330 && s < -900; tail.forEach((g, i) => { g.visible = on; if (!on) return; const k = S0 + s - 39 - i * 12.5, a = enoden.at(k - 1.3), b = enoden.at(k + 1.3); g.position.set((a.x + b.x) / 2, (a.y + b.y) / 2 + .1, (a.z + b.z) / 2); g.rotation.set(-Math.atan2(b.y - a.y, 2.6), Math.atan2(b.x - a.x, b.z - a.z), 0, 'YXZ'); }); };
  buildHiratsuka(ctx); buildTower(ctx, -1046.1, 1139.4);
  return { near: { update(t, f, cam) { const d = Math.hypot(cam.position.x - CROSSING.x, cam.position.y, cam.position.z - CROSSING.z), on = d < 2600; detail.visible = true; cg.visible = on; if (on) placeCars(t);
    const s = f.trainAt; placeTail(s); train.visible = s != null && f.cam.dist < 4000; gates.forEach((g, i) => { g.visible = i === (s != null && Math.abs(s) < 220 ? 1 : 0); }); if (train.visible) place(S0 + s); track.visible = true; } } };
}

// ---------------------------------------------------------------- gymnasiums built from their footprints
const geo = (pos, idx) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); const q = g.toNonIndexed(); q.computeVertexNormals(); return q; };
// walls: [ring, bottom, top]; the ring runs either way
function walls(ring, y0, y1) { const P = [], I = [], a = ring.reduce((s, p, i) => { const q = ring[(i + 1) % ring.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) > 0, r = a ? ring : [...ring].reverse(); r.forEach((p, i) => { const q = r[(i + 1) % r.length], n = P.length / 3; P.push(p[0], y0, p[1], q[0], y0, q[1], q[0], y1, q[1], p[0], y1, p[1]); I.push(n, n + 2, n + 1, n, n + 3, n + 2); }); return geo(P, I); }
function flat(ring, y) { const s = ring.map(p => new THREE.Vector2(p[0], p[1])), I = THREE.ShapeUtils.triangulateShape(s, []).flat(), up = (() => { const [a, b, c] = [0, 1, 2].map(i => s[I[i]]); return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x) < 0; })(); if (!up) for (let i = 0; i < I.length; i += 3) [I[i + 1], I[i + 2]] = [I[i + 2], I[i + 1]]; return geo(s.flatMap(v => [v.x, y, v.y]), I); }
// a roof given as a height over a grid: f(i / n, j / m) -> [x, y, z]; smooth normals
function sheet(n, m, f) { const P = [], I = []; for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) P.push(...f(i / n, j / m)); for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, b = a + 1, c = a + n + 1, d = c + 1; I.push(a, c, b, b, c, d); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g; }
const box4 = (O, U, V, u0, u1, v0, v1) => [[u0, v0], [u1, v0], [u1, v1], [u0, v1]].map(([a, b]) => [O[0] + U[0] * a + V[0] * b, O[1] + U[1] * a + V[1] * b]);
function mesher({ scene, patch }) { return (g, mat) => { const m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true; if (!mat.userData.done) { mat.userData.done = 1; patch(mat); } scene.add(m); return m; }; }

// Hiratsuka General Gymnasium: a white box with a round dome, a long hall with a long dome, a barrel-roofed hall with a round window in its gable
// (heights from the airborne survey; tiles, glass and gable after the photo in 3d/private/hiratsuka_photo.jpg, taken from the square to the south-west)
// walls with a texture laid out in metres: size = metres covered by one repeat of the map
function clad(ring, y0, y1, size, open = false) { const P = [], T = []; let u = 0; ring.forEach((p, i) => { if (open && i === ring.length - 1) return; const q = ring[(i + 1) % ring.length], L = Math.hypot(q[0] - p[0], q[1] - p[1]); for (const [a, h] of [[0, 0], [1, 1], [1, 0], [0, 0], [0, 1], [1, 1]]) { const c = a ? q : p; P.push(c[0], h ? y1 : y0, c[1]); T.push((u + a * L) / size, (h ? y1 - y0 : 0) / size); } u += L; }); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.computeVertexNormals(); return g; }
// a drawn grid: n x m panes, line width and colours; shade varies a little from pane to pane
function grid(n, m, line, pane, w, vary) { const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d'), X = 1024 / n, Y = 1024 / m; let r = 7; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647; g.fillStyle = line; g.fillRect(0, 0, 1024, 1024); for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const k = 1 + (rnd() - .5) * vary; g.fillStyle = `rgb(${pane.map(v => Math.round(Math.min(255, v * k))).join(',')})`; g.fillRect(i * X + w / 2, j * Y + w / 2, X - w, Y - w); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; }
// the observation tower on Enoshima (59.8 m): a white frame that widens upwards round a slim shaft, two decks and a small lantern
function buildTower({ scene, groundHeight, std }, x, z) {
  const g = new THREE.Group(), y0 = groundHeight(x, z), white = std({ color: 0xeef0ee, roughness: .5 }), glass = std({ color: 0x4a6470, roughness: .1 }), H = 45, R = h => 4.6 + 3.6 * (h / H) ** 1.4, N = 12, p = (i, h) => { const a = i / N * Math.PI * 2; return new THREE.Vector3(Math.cos(a) * R(h), h, Math.sin(a) * R(h)); };
  const cyl = (r0, r1, h, y, m, n = 28) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, h, n), m); o.position.y = y + h / 2; g.add(o); }, seg = [], L = 7;
  for (let i = 0; i < N; i++) for (let j = 0; j < L; j++) { const a = H * j / L, b = H * (j + 1) / L; seg.push([p(i, a), p(i, b), .17], [p(i, a), p(i + (j % 2 ? 1 : -1), b), .11], [p(i, b), p(i + 1, b), .11]); }
  const bars = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1, 1, 6), white, seg.length), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
  seg.forEach(([a, b, r], i) => { const d = b.clone().sub(a), l = d.length(); M.compose(a.clone().add(b).multiplyScalar(.5), Q.setFromUnitVectors(up, d.divideScalar(l)), new THREE.Vector3(r, l, r)); bars.setMatrixAt(i, M); }); bars.frustumCulled = false; g.add(bars);
  cyl(2.3, 2.3, H, 0, white); cyl(8.2, 8.6, 1, H - 4.6, white); cyl(7.4, 7.4, 3, H - 3.6, glass); cyl(8.8, 8.8, .9, H - .6, white); cyl(7.9, 7.9, .25, H + 1.3, white); cyl(3.6, 3.6, 4.2, H + .3, glass); cyl(4.4, 4.2, .7, H + 4.5, white); cyl(1.7, 1.7, 3.4, H + 5.2, glass); cyl(2.1, .3, 1.6, H + 8.6, white); cyl(.16, .1, 4.6, H + 10.2, white, 8);
  g.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); g.position.set(x, y0, z); scene.add(g);
}
function buildHiratsuka(ctx) {
  const { std, marks } = ctx, add = mesher(ctx), G = marks.hira1, y = G.ground, D = THREE.DoubleSide, k = new Kit(std);
  const white = std({ color: 0xc9cacb, roughness: .8, side: D }), dome = std({ color: 0xd3d6da, roughness: .42, metalness: .25, side: D }), steel = std({ color: 0xaab4bd, roughness: .3, metalness: .55, side: D }), infill = std({ color: 0xa9b3b6, roughness: .6, side: D }), pale = std({ color: 0xe2e0da, roughness: .6, side: D }), dark = std({ color: 0x33434c, roughness: .08, metalness: .1, side: D }), beige = std({ color: 0xbdb39c, roughness: .8, side: D });
  const tile = std({ map: grid(12, 20, '#8b9a93', [176, 189, 181], 5, .1), roughness: .55, side: D }), glass = std({ map: grid(2, 3, '#cdd6d2', [92, 128, 118], 26, .16), roughness: .16, metalness: .1, side: D }), bay = std({ map: grid(2, 3, '#dde3df', [134, 164, 152], 26, .12), roughness: .2, side: D }), frost = std({ map: grid(3, 3, '#dfe4e6', [152, 166, 174], 22, .06), roughness: .35, side: D });
  const band = k.mat({ color: 0x33434c, roughness: .08 }), rim = k.mat({ color: 0xe4e2dc, roughness: .8 }), lat = k.mat({ color: 0xeceae4, roughness: .5 });
  const U = [.9834, -.1814], V = [.1814, .9834], A = [-13765.4, -3550.1], B = [-13814.8, -3535.9], C = [-13711.5, -3484.4], a = -Math.atan2(U[1], U[0]), at = (O, u, v) => [O[0] + U[0] * u + V[0] * v, O[1] + U[1] * u + V[1] * v];
  const block = (ring, h, mat, size, y0 = -1) => { add(clad(ring, y + y0, y + h, size), mat); add(flat(ring, y + h), white); };
  // the low part: tiles, with the curved bay (6 m high) cut out of its outline and the glass front of the entrance court laid over it
  const near = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < .4, i0 = G.ring.findIndex(p => near(p, [-13766.3, -3472.1])), i1 = G.ring.findIndex(p => near(p, [-13796.3, -3466.5])), arc = G.ring.slice(i0, i1 + 1);
  block(G.ring.filter((p, i) => i <= i0 || i >= i1), 9, tile, 4);
  add(clad(arc, y + .9, y + 6.2, 3.9, true), bay); add(clad(arc, y - 1, y + .9, 4, true), tile); add(flat(arc, y + 6.2), white);
  const court = [[-13706.4, -3485.3], [-13709.6, -3502.4], [-13739.4, -3497.0], [-13738.1, -3490.6], [-13750.6, -3488.3], [-13749.5, -3482.5], [-13761.4, -3480.3]], cx = -13728, cz = -3480, fwd = court.map(p => { const x = cx - p[0], z = cz - p[1], L = Math.hypot(x, z); return [p[0] + x / L * .35, p[1] + z / L * .35]; }); add(clad(fwd, y + .3, y + 8.3, 3.6, true), glass);
  block([[-13709.6, -3502.4], [-13706.4, -3485.3], [-13696.4, -3487.0], [-13699.6, -3504.6]], 12, tile, 4, 8);
  const main = box4(A, U, V, 0, 62.5, 0, 47.5), west = box4(B, U, V, 0, 42.7, 0, 71.6); block(main, 16, frost, 6, 9); add(clad(main, y - 1, y + 9, 4), tile); block(west, 11.3, tile, 4);
  // parapets
  const edge = (O, u0, u1, v0, v1, h) => { for (const [p, q, s, d] of [[(u0 + u1) / 2, v0, u1 - u0, 0], [(u0 + u1) / 2, v1, u1 - u0, 0], [u0, (v0 + v1) / 2, v1 - v0, 1], [u1, (v0 + v1) / 2, v1 - v0, 1]]) { const [x, z] = at(O, p, q); k.box(rim, x, y + h + .25, z, s + .5, .6, .5, a + (d ? -Math.PI / 2 : 0)); } };
  edge(A, 0, 62.5, 0, 47.5, 16); edge(B, 0, 42.7, 0, 71.6, 11.3);
  add(sheet(48, 14, (i, j) => { const t = i * 6.28319, r = 17 * Math.sin(j * 1.5708), [x, z] = at(A, 30.4 + Math.cos(t) * r, 23.7 + Math.sin(t) * r); return [x, y + 16 + 6 * Math.cos(j * 1.5708), z]; }), dome);
  add(sheet(64, 14, (i, j) => { const t = i * 6.28319, r = 14.5 * Math.sin(j * 1.5708), s = Math.sin(t), [x, z] = at(B, 20.5 + Math.cos(t) * r, 34 + s * r + Math.sign(s) * Math.min(Math.abs(s) * 6, 1) * 11.5 * Math.sin(j * 1.5708)); return [x, y + 11.3 + 4.7 * Math.cos(j * 1.5708), z]; }), dome);
  // the barrel-roofed hall: tiled walls, an arched rim on both gables, a round window with a lattice globe over a slim bay on the side of the square
  const L = 41.5, W = 21.4, R = W / 2, y0 = y + 16.5, h = 9.5, m = 11, up = 3.4; block(box4(C, U, V, 0, L, 0, W), 16.5, tile, 4);
  add(sheet(2, 24, (i, j) => { const t = Math.PI * (1 - j), [x, z] = at(C, i * L, R + Math.cos(t) * R); return [x, y0 + h * Math.sin(t), z]; }), steel);
  for (const [u, o] of [[.05, -1], [L - .05, 1]]) {
    add(sheet(40, 1, (i, j) => { const t = Math.PI * i, [x, z] = at(C, u, R + Math.cos(t) * R * j); return [x, y0 + h * Math.sin(t) * j, z]; }), infill);
    add(sheet(40, 1, (i, j) => { const t = Math.PI * i, q = j ? 1.02 : .85, [x, z] = at(C, u + o * .4, R + Math.cos(t) * R * q); return [x, y0 + h * Math.sin(t) * q, z]; }), pale);
    add(sheet(40, 1, (i, j) => { const t = Math.PI * i, [x, z] = at(C, u + o * .4 * j, R + Math.cos(t) * R * .85); return [x, y0 + h * Math.sin(t) * .85, z]; }), pale);
  }
  const O = at(C, -.5, m), Y = y0 + up, disc = (r0, r1, u, mat) => add(sheet(48, 1, (i, j) => { const t = i * 6.28319, r = j ? r1 : r0, [x, z] = at(C, u, m + Math.cos(t) * r); return [x, Y + Math.sin(t) * r, z]; }), mat);
  disc(2.9, 3.8, -.6, pale); disc(0, 2.95, -.45, dark); add(sheet(48, 1, (i, j) => { const t = i * 6.28319, [x, z] = at(C, -.6 * j, m + Math.cos(t) * 3.8); return [x, Y + Math.sin(t) * 3.8, z]; }), pale);
  { const g = new THREE.IcosahedronGeometry(2.85, 3), P = g.attributes.position, seen = new Set(), v = i => [P.getX(i), P.getY(i), P.getZ(i)];
    for (let i = 0; i < P.count; i += 3) for (const [p, q] of [[i, i + 1], [i + 1, i + 2], [i + 2, i]]) { const b = v(p), c = v(q), key = [b, c].map(e => e.map(n => n.toFixed(2)).join()).sort().join('|'); if (seen.has(key) || b[0] * U[0] + b[2] * U[1] > .3) continue; seen.add(key); k.bar(lat, [O[0] + b[0], Y + b[1], O[1] + b[2]], [O[0] + c[0], Y + c[1], O[1] + c[2]], .11); } }
  const shaft = [...Array(13).keys()].map(i => { const t = Math.PI * i / 12; return at(C, -1.9 * Math.sin(t), m - 2.2 * Math.cos(t)); }); add(clad(shaft, y - 1, y0 - .6, 4, true), beige); add(flat(shaft, y0 - .6), pale);
  for (const e of [-1, 1]) { const [x, z] = at(C, -.12, m + e * 3); k.box(band, x, y + 4, z, .3, 8, 1.1, a); }
  for (const [q, l] of [[12.6, 30], [6.4, 24]]) { const [x, z] = at(C, L / 2, W); k.box(band, x, y + q, z, l, 2.2, .24, a); for (let i = 0; i <= l; i += 2) { const [e, f] = at(C, L / 2 - l / 2 + i, W + .1); k.box(rim, e, y + q, f, .16, 2.4, .2, a); } }
  ctx.scene.add(k.done(ctx.patch));
}

// Hiroshima Green Arena: an oval roof of two half shells around an eye-shaped ridge, and the small arena beside it (heights estimated)
function buildArena(ctx) {
  const { std, marks, slots } = ctx, add = mesher(ctx), D = THREE.DoubleSide, G = marks.arena, y = G.ground, wall = std({ map: slots.concrete.map, color: 0xb0aca2, roughness: .9, side: D }), glass = std({ color: 0x2c3c44, roughness: .07, metalness: .1, side: D }), green = std({ color: 0x3d5650, roughness: .5, metalness: .25, side: D }), seam = std({ color: 0x2d413c, roughness: .6, side: D }), lip = std({ color: 0xa9b0ab, roughness: .6, side: D });
  const cx = G.ring.reduce((s, p) => s + p[0], 0) / G.ring.length, cz = G.ring.reduce((s, p) => s + p[1], 0) / G.ring.length, C = [5057.6, 2287.2], d = [.300, -.954], n = [.954, .300], a = 56.6, b = 44.6, E0 = 11, at = (s, t) => [C[0] + d[0] * s + n[0] * t, C[1] + d[1] * s + n[1] * t];
  add(walls(G.ring, y - 1, y + 4.2), wall); add(walls(G.ring.map(p => [C[0] + (p[0] - C[0]) * .985, C[1] + (p[1] - C[1]) * .985]), y + 4, y + E0), glass);
  const H = r => E0 + 15.5 * Math.pow(Math.max(0, 1 - r * r), .62), eye = s => 8.5 * Math.pow(Math.max(0, 1 - (s / 36) ** 2), .8);       // eye: half width of the opening between the two shells
  for (const e of [-1, 1]) add(sheet(60, 26, (i, j) => { const s = a * Math.sin((i * 2 - 1) * 1.5708), T = b * Math.sqrt(Math.max(0, 1 - (s / a) ** 2)), w = Math.min(eye(s), T * .8), t = w + (T - w) * j, r = Math.min(1, Math.hypot(s / a, t / b)), [x, z] = at(s, e * t); return [x, y + H(r) + 2.2 * Math.max(0, 1 - Math.abs(s) / 40) * (1 - j) ** 2, z]; }), green);
  // seams that follow the oval
  for (const q of [.32, .48, .62, .74, .85, .95]) add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([...Array(64).keys()].map(i => { const t = i / 64 * 6.28319, s = a * q * Math.cos(t), v = b * q * Math.sin(t), [x, z] = at(s, Math.sign(v || 1) * Math.max(Math.abs(v), eye(s))); return new THREE.Vector3(x, y + H(q) + .12, z); }), true), 160, .14, 4, true), seam);
  add(sheet(48, 2, (i, j) => { const s = (i * 2 - 1) * 36, w = eye(s), [x, z] = at(s, (j * 2 - 1) * w); return [x, y + H(Math.hypot(s / a, w / b)) + 1.0, z]; }), glass);
  for (const o of [-3, 3]) add(sheet(24, 8, (i, j) => { const t = Math.PI * j, s = (i * 2 - 1) * 19, [x, z] = at(s, o - 2.4 * Math.cos(t)); return [x, y + E0 + 14.6 + 2.6 * Math.sin(t), z]; }), green);
  add(sheet(96, 1, (i, j) => { const t = i * 6.28319, k = j ? 1.035 : .97, [x, z] = at(a * k * Math.cos(t), b * k * Math.sin(t)); return [x, y + E0 + (j ? -.3 : .5), z]; }), lip);
  const S = marks.arena2, sy = S.ground; add(walls(S.ring, sy - 1, sy + 8), wall); add(flat(S.ring, sy + 8), lip);
  { const c = [5134.5, 2313], hw = 23, hl = 28; add(sheet(2, 24, (i, j) => { const t = (j * 2 - 1), s = (i * 2 - 1) * hl; return [c[0] + d[0] * s + n[0] * t * hw, sy + 8 + 6.5 * (1 - t * t), c[1] + d[1] * s + n[1] * t * hw]; }), green); for (const e of [-1, 1]) { const P = [], I = []; for (let j = 0; j <= 20; j++) { const t = j / 10 - 1; P.push(c[0] + d[0] * e * hl + n[0] * t * hw, sy + 8 + 6.5 * (1 - t * t), c[1] + d[1] * e * hl + n[1] * t * hw); if (j > 1) I.push(0, j - 1, j); } add(geo(P, I), glass); } }
}
// a plain gymnasium on a four-cornered footprint: low gable roof along its long side, high windows, roof vents
function buildHall(ctx, G, { eave, rise, roof, wall: wc, vents = 0, base = 0 }) {
  const { std, slots } = ctx, add = mesher(ctx), D = THREE.DoubleSide, R4 = G.ring, L = (p, q) => Math.hypot(q[0] - p[0], q[1] - p[1]), long = L(R4[0], R4[1]) > L(R4[1], R4[2]) ? 0 : 1, O = R4[long], P1 = R4[(long + 1) % 4], P3 = R4[(long + 3) % 4], lu = L(O, P1), lv = L(O, P3), U = [(P1[0] - O[0]) / lu, (P1[1] - O[1]) / lu], V = [(P3[0] - O[0]) / lv, (P3[1] - O[1]) / lv], y = G.ground + base, at = (u, v) => [O[0] + U[0] * u + V[0] * v, O[1] + U[1] * u + V[1] * v], a = -Math.atan2(U[1], U[0]);
  const wall = std({ map: slots.concrete.map, color: new THREE.Color(wc).multiplyScalar(1.45), roughness: .9, side: D }), top = std({ color: roof, roughness: .42, metalness: .3, side: D }), k = new Kit(std), band = k.mat({ color: 0x2f3e46, roughness: .08 }), trim = k.mat({ color: 0xdfddd6, roughness: .7 }), vent = k.mat({ color: 0x9a9a92, roughness: .6 });
  add(walls(R4, y - 6, y + eave), wall);
  for (const e of [0, 1]) add(sheet(2, 6, (i, j) => { const v = e ? lv - j * lv / 2 : j * lv / 2, [x, z] = at(-.8 + i * (lu + 1.6), v + (j ? 0 : e ? .8 : -.8)); return [x, y + eave + rise * j + .25, z]; }), top);
  for (const u of [0, lu]) { const p = at(u, 0), q = at(u, lv), m = at(u, lv / 2); add(geo([p[0], y + eave, p[1], q[0], y + eave, q[1], m[0], y + eave + rise, m[1]], [0, 1, 2]), wall); }
  for (const [u, v, s, d] of [[lu / 2, -.06, lu, 0], [lu / 2, lv + .06, lu, 0], [-.06, lv / 2, lv, 1], [lu + .06, lv / 2, lv, 1]]) { const [x, z] = at(u, v), t = a + (d ? -Math.PI / 2 : 0); k.box(band, x, y + eave - 2.2, z, s - 5, 1.8, .2, t); k.box(band, x, y + 2.2, z, s * .7, 2.8, .2, t); k.box(trim, x, y + eave, z, s + 1, .5, .5, t); for (let i = 1; i < s / 6; i++) { const w = i * 6 - s / 2, X = x + (d ? V[0] : U[0]) * w, Z = z + (d ? V[1] : U[1]) * w; k.box(trim, X, y + eave / 2, Z, .5, eave, .34, t); } }
  for (let i = 0; i < vents; i++) for (const e of [.28, .72]) { const [x, z] = at(lu * (i + .8) / (vents + .6), lv * e); k.box(vent, x, y + eave + rise * .56 + .7, z, 3.4, .9, lv * .16, a); }
  ctx.scene.add(k.done(ctx.patch));
}

// ---------------------------------------------------------------- the red line across the map
export function buildRoute({ scene, legs }) {
  const tubes = legs.map(({ a, b, h }) => { const n = 220, P = [...Array(n + 1).keys()].map(i => { const f = i / n; return new THREE.Vector3(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f + 4 * h * f * (1 - f), a[2] + (b[2] - a[2]) * f); });
    const m = new THREE.ShaderMaterial({ uniforms: { uHead: { value: 0 }, uTail: { value: 0 }, uW: { value: 1 }, uCurv: { value: CURV }, uCurvC: curvC },
      vertexShader: 'uniform float uW, uCurv; uniform vec2 uCurvC; varying float vF; varying vec3 vN; void main() { vF = uv.x; vec3 p = position + normal * uW * distance(cameraPosition, position); vN = normal; p.y -= dot(p.xz - uCurvC, p.xz - uCurvC) * uCurv; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0); }',
      fragmentShader: 'uniform float uHead, uTail; varying float vF; varying vec3 vN; void main() { if (vF > uHead || vF < uTail) discard; float l = 0.65 + 0.35 * vN.y; gl_FragColor = vec4(vec3(2.1, 0.05, 0.035) * l * (1.0 + 2.0 * exp(-(uHead - vF) * 45.0)), 1.0); }' });
    const q = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 400, 1, 10, false), m); q.frustumCulled = false; q.renderOrder = 6; scene.add(q); return q; });
  return { update(t, f) { tubes.forEach((q, i) => { const r = f.route?.[i]; q.visible = !!r && r.head > .001; if (r) Object.assign(q.material.uniforms, { uHead: { value: r.head }, uTail: { value: r.tail || 0 }, uW: { value: (r.w || 1) * .0030 } }); }); } };
}

export const PLACES = {
  shonan: { surveys: ['cross', 'gym', 'koshi', 'saka', 'hira'], shore: true, build: buildShonan,
    carve(meta, heights, c) { enoden ??= c.polyline(c.sc.rail.enoden[0]); if (['sv_koshi', 'strip'].includes(meta.name)) levelTrackBed({ meta, heights }, [-60, 280, -100, 185], 4.5, 9, 12); if (meta.name !== 'sv_cross') return; levelTrackBed({ meta, heights }, [CROSSING.x - 450, CROSSING.x + 450, CROSSING.z - 160, CROSSING.z + 160], 6, 15, 40); streetFirst(c.groundHeight); },
    sink: meta => meta.name === 'sv_cross' ? sink : null, fine: (x, z) => Math.hypot(x - CROSSING.x, z - CROSSING.z) < 330,
    noTree: (x, z) => Math.hypot(x + 1927.3, z + 557.2) < 3 || x > -60 && x < 280 && z > -100 && z < 185 && (() => { const t = enoden.at(enoden.project(x, z)); return Math.hypot(t.x - x, t.z - z) < 6; })() || x - CROSSING.x > -7 && x - CROSSING.x < 26 && z - CROSSING.z > -52 && z - CROSSING.z < 0 || Math.abs(x - CROSSING.x) < 90 && z - CROSSING.z > -7 && z - CROSSING.z < 60,          // road, rails and sea wall: signs and poles, not trees
    pine: (x, z, h) => h > 4 && (z > 250 && x > 200 && x < 6000 || z > -700 && z < 900 && x < -900 && x > -4000) },
  hiroshima: { surveys: [], build(c) { buildArena(c); buildHall(c, c.marks.ishida, { eave: 14, rise: 4.2, roof: 0xd9dcdc, wall: 0xc9c3b6, vents: 6 }); return {}; } },
  noshiro: { surveys: [], build(c) { buildHall(c, c.marks.gym, { eave: 12, rise: 2.2, roof: 0xe2e5e8, wall: 0xcfc8ba }); return {}; } },
};
