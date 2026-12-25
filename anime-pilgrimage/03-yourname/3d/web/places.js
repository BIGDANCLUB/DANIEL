// Hand-made models at the four spots (sizes and heights measured where the survey reaches, otherwise simple and generic) and the red route line.
import * as THREE from 'three';
import { buildCar } from './models/railcar.js';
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

// ---------------------------------------------------------------- 1. the stairs beside Suga Shrine: s runs up the stairs, t to the right of someone climbing
const SA = [82, 26], SU = [-0.5215, 0.8533], AT = (s, t) => [SA[0] + SU[0] * s - SU[1] * t, SA[1] + SU[1] * s + SU[0] * t], ST = (x, z) => [(x - SA[0]) * SU[0] + (z - SA[1]) * SU[1], -(x - SA[0]) * SU[1] + (z - SA[1]) * SU[0]];
const PROF = [[2, 21.98], [7.6, 24.75], [8.6, 24.82], [13.1, 27.2], [14.1, 27.45], [18, 29.42]], T0 = -4.2, T1 = 1.1;       // measured in the point cloud: three flights, two landings
const prof = s => { if (s <= PROF[0][0]) return PROF[0][1]; for (let i = 1; i < PROF.length; i++) if (s <= PROF[i][0]) { const [a, b] = PROF[i - 1], [c, d] = PROF[i]; return b + (d - b) * (s - a) / (c - a); } return PROF.at(-1)[1]; };
function buildStairs({ scene, groundHeight, patch, std, slots }) {
  const k = new Kit(std), A = -Math.atan2(SU[1], SU[0]), conc = k.mat({ map: slots.concrete.map, color: 0xd6d0c4, roughness: .95 }), edge = k.mat({ color: 0xb8b3a8 }), red = k.mat({ color: 0xa8231c, roughness: .45, metalness: .1 }), wall = k.mat({ map: slots.concrete.map, color: 0x8f8b80 }), steel = k.mat({ color: 0x9aa0a4, roughness: .4, metalness: .6 });
  const W = T1 - T0, tm = (T0 + T1) / 2;
  for (const [i, n] of [[0, 17], [2, 15], [4, 12]]) { const [a, ya] = PROF[i], [b, yb] = PROF[i + 1], d = (b - a) / n, r = (yb - ya) / n;
    for (let j = 0; j < n; j++) { const y = ya + r * (j + 1), s = a + d * (j + .5), [x, z] = AT(s, tm), [ex, ez] = AT(a + d * j + .03, tm); k.box(conc, x, y - .55, z, d + .002, 1.1, W, A); k.box(edge, ex, y - .012, ez, .07, .03, W - .02, A); } }
  for (const i of [1, 3]) { const [a, ya] = PROF[i], [b, yb] = PROF[i + 1], [x, z] = AT((a + b) / 2, tm); k.box(conc, x, (ya + yb) / 2 - .5, z, b - a + .02, 1.02, W, A); }
  // red rails: one pair in the middle, one at each side
  for (const t of [T0 + .18, -1.72, -1.38, T1 - .18]) { const run = [1.7, 7.6, 8.6, 13.1, 14.1, 18.2];
    for (let i = 0; i < run.length - 1; i++) for (const h of [.86, .5]) { const p = AT(run[i], t), q = AT(run[i + 1], t); k.bar(red, [p[0], prof(run[i]) + h + .08, p[1]], [q[0], prof(run[i + 1]) + h + .08, q[1]], .055); }
    for (let s = 1.7; s <= 18.3; s += 1.18) { const [x, z] = AT(s, t); k.box(red, x, prof(s) + .5, z, .06, 1.0, .06, A); } }
  // retaining walls that follow the slope: a house on the left, the shrine's bank on the right
  for (const [t, up] of [[T0 - .16, 1.0], [T1 + .16, 1.05]]) for (let s = 2.2; s < 18; s += 1) { const [x, z] = AT(s + .5, t), [gx, gz] = AT(s + .5, t + Math.sign(t) * 2.2), top = Math.max(prof(s + .5) + up, Math.min(groundHeight(gx, gz) + .35, prof(s + .5) + 4.5)); k.box(wall, x, top - 3, z, 1.002, 6, .3, A); }
  scene.add(k.done(patch));
}

// ---------------------------------------------------------------- 2. the green footbridge in front of Shinanomachi Station (deck height and width measured)
const FB = [[-266, 661], [-231, 646]], DECK = 40.3;
function buildFootbridge({ scene, groundHeight, patch, std, slots }) {
  const k = new Kit(std), [p, q] = FB, L = Math.hypot(q[0] - p[0], q[1] - p[1]), u = [(q[0] - p[0]) / L, (q[1] - p[1]) / L], n = [-u[1], u[0]], a = -Math.atan2(u[1], u[0]), at = (s, t) => [p[0] + u[0] * s + n[0] * t, p[1] + u[1] * s + n[1] * t], hw = 2.2;
  const green = k.mat({ color: 0x5f9484, roughness: .55 }), top = k.mat({ color: 0x86a89a, roughness: .9 }), pale = k.mat({ color: 0xaeb8b0, roughness: .6 }), conc = k.mat({ map: slots.concrete.map, color: 0xa8a59c }), rail = k.mat({ color: 0xc4ccc6, roughness: .4, metalness: .4 });
  const [mx, mz] = at(L / 2, 0); k.box(top, mx, DECK - .1, mz, L + 3, .2, 2 * hw, a); for (const t of [-hw, hw]) { const [x, z] = at(L / 2, t); k.box(green, x, DECK - .55, z, L + 3, 1.15, .22, a); k.box(rail, x, DECK + 1.12, z, L + 3, .07, .09, a); }
  for (const t of [-hw, hw]) for (let s = -1.4; s <= L + 1.4; s += .17) { const [x, z] = at(s, t); k.box(Math.abs(s % 2) < .1 ? green : pale, x, DECK + .58, z, .035, 1.1, .035, a); }
  for (const s of [.6, L * .5, L - .6]) for (const t of [-1.3, 1.3]) { const [x, z] = at(s, t), g = groundHeight(x, z); k.box(conc, x, (g + DECK - .9) / 2, z, .75, DECK - .9 - g, .75, a); }
  // stairs down on the station side at both ends
  for (const s0 of [-.2, L + .2]) { const [bx, bz] = at(s0, -hw), dir = [-n[0], -n[1]], run = 13.5, [ex, ez] = [bx + dir[0] * run, bz + dir[1] * run], g = groundHeight(ex, ez), H = DECK - g, N = Math.round(H / .165), sa = -Math.atan2(dir[1], dir[0]);
    for (let i = 0; i < N; i++) { const f = (i + .5) / N; k.box(top, bx + dir[0] * run * f, DECK - H * (i + 1) / N + .08, bz + dir[1] * run * f, run / N + .02, .16, 2.4, sa); }
    for (const o of [-1.25, 1.25]) { const P = [bx + u[0] * o, bz + u[1] * o], Q = [ex + u[0] * o, ez + u[1] * o]; k.bar(green, [P[0], DECK - .35, P[1]], [Q[0], g - .1, Q[1]], .14, .5); k.bar(rail, [P[0], DECK + 1.1, P[1]], [Q[0], g + 1.1, Q[1]], .08); for (let i = 0; i <= 40; i++) { const f = i / 40; k.box(pale, P[0] + (Q[0] - P[0]) * f, DECK - H * f + .5, P[1] + (Q[1] - P[1]) * f, .035, 1.15, .035, sa); } } }
  scene.add(k.done(patch));
}

// ---------------------------------------------------------------- a railway along a line of the map: ballast, rails, sleepers, a train
function buildLine({ scene, groundHeight, patch, std, polyline }, pts, { from, near, len, cars, gauge = 1.067, lift = .15, offsets = [0] }) {
  const flat = pts.map(([x, , z]) => [x, groundHeight(x, z) + lift, z]); let y = flat.map(p => p[1]); for (let k = 0; k < 24; k++) y = y.map((v, i) => (y[Math.max(i - 1, 0)] + 2 * v + y[Math.min(i + 1, y.length - 1)]) / 4);
  const line = polyline(flat.map((p, i) => [p[0], y[i], p[2]])), S0 = line.nearest(...near), g = new THREE.Group(), a = Math.max(S0 - from, 2), b = Math.min(S0 + len, line.length - 2), bed = std({ color: 0x7a7066 }), rail = std({ color: 0x9a918a, roughness: .4, metalness: .6 }), wood = std({ color: 0x5b534b }), TOP = .32;
  const ribbon = (off, w, dy, mat) => { const pos = [], idx = [], m = Math.ceil((b - a) / 4); for (let i = 0; i <= m; i++) { const p = line.at(a + (b - a) * i / m), L = Math.hypot(p.dx, p.dz), nx = -p.dz / L, nz = p.dx / L; for (const e of [-1, 1]) pos.push(p.x + nx * (off + e * w / 2), p.y + dy, p.z + nz * (off + e * w / 2)); if (i < m) { const q = i * 2; idx.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } }
    const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); G.setIndex(idx); g.add(new THREE.Mesh(G, mat)); };
  const M = new THREE.Matrix4(), q = [];
  for (const o of offsets) { ribbon(o, 3.4, .08, bed); for (const e of [-1, 1]) ribbon(o + e * gauge / 2, .09, TOP, rail); for (let k = a; k < b; k += .66) { const p = line.at(k), L = Math.hypot(p.dx, p.dz); q.push([p.x - p.dz / L * o, p.y + .13, p.z + p.dx / L * o, Math.atan2(p.dx, p.dz)]); } }
  const sl = new THREE.InstancedMesh(new THREE.BoxGeometry(2.1, .14, .22), wood, q.length); q.forEach((v, i) => sl.setMatrixAt(i, M.makeRotationY(v[3]).setPosition(v[0], v[1], v[2]))); sl.frustumCulled = false; g.add(sl); scene.add(adopt(g, patch));
  const set = Array.from({ length: cars || 0 }, (_, i) => { const c = adopt(buildCar({ cab: i === 0 ? 'rear' : i === cars - 1 ? 'front' : 'none', pantograph: false }), patch); scene.add(c); return c; });
  const place = (at, off) => set.forEach((c, i) => { const s = at + (i - (cars - 1) / 2) * 15.4, u = line.at(s - 4), v = line.at(s + 4), L = Math.hypot(v.x - u.x, v.z - u.z), nx = -(v.z - u.z) / L * off, nz = (v.x - u.x) / L * off; c.position.set((u.x + v.x) / 2 + nx, (u.y + v.y) / 2 + TOP, (u.z + v.z) / 2 + nz); c.rotation.set(-Math.atan2(v.y - u.y, 8), Math.atan2(v.x - u.x, v.z - u.z), 0, 'YXZ'); });
  return { line, S0, g, set, place };
}

// ---------------------------------------------------------------- 3. Hida-Furukawa Station: tracks, platforms, roofs and both footbridges placed from the map and the photo, heights assumed
function buildHida(ctx) {
  const { scene, groundHeight, patch, std, slots, tracks } = ctx, near = [195, 96], ways = tracks.map((t, i) => buildLine(ctx, t, { from: i ? 60 : 420, near, len: i ? 200 : 420, cars: i ? 0 : 2 })), way = ways[0], { line, S0 } = way, k = new Kit(std);
  const dark = k.mat({ map: slots.metalRoof.map, color: 0x5d5650, roughness: .6 }), conc = k.mat({ map: slots.concrete.map, color: 0xb4b0a6 }), brown = k.mat({ color: 0x6e5444, roughness: .7 }), cream = k.mat({ color: 0xd9cfb6 }), glass = k.mat({ color: 0x5c7078, roughness: .1, metalness: .2 }), wood = k.mat({ color: 0x5a4032 }), yellow = k.mat({ color: 0xd9b400 });
  const U = [.7856, .6188], N = [-.6188, .7856], A = -Math.atan2(U[1], U[0]), y0 = line.at(S0 + 50).y, at = (s, o) => [near[0] + U[0] * s + N[0] * o, near[1] + U[1] * s + N[1] * o];      // s along the station, o towards the town
  const slab = (m, s0, s1, o0, o1, y, h) => { const [x, z] = at((s0 + s1) / 2, (o0 + o1) / 2); k.box(m, x, y - h / 2, z, s1 - s0, h, o1 - o0, A); };
  for (const [s0, s1, o0, o1, e] of [[-4, 124, 3.3, 7.4, [3.9]], [-14, 118, -8.1, -3.6, [-4.2, -7.5]]]) { slab(conc, s0, s1, o0, o1, y0 + 1.15, 1.6); for (const o of e) slab(yellow, s0, s1, o - .15, o + .15, y0 + 1.165, .03); }
  const roof = (s0, s1, o0, o1) => { slab(dark, s0, s1, o0, o1, y0 + 4.5, .2); const om = (o0 + o1) / 2; slab(wood, s0, s1, om - .1, om + .1, y0 + 4.3, .25); for (let s = s0 + 1.5; s < s1; s += 4.5) { const [x, z] = at(s, om); k.box(wood, x, y0 + 2.7, z, .2, 3.2, .2, A); k.box(wood, x, y0 + 4.1, z, .14, .14, o1 - o0 - .4, A); } };
  roof(43, 76, 3.3, 7.6); roof(56, 77, -8.4, -4.4); { const [x, z] = at(54, -6.2); k.box(cream, x, y0 + 2.4, z, 4.2, 2.6, 2.6, A); k.box(dark, x, y0 + 3.8, z, 4.8, .2, 3.4, A); }
  // the station's own footbridge: a covered U, stairs down along both platforms
  { const Y = y0 + 6.3, wall = (p, q, y) => { for (const o of [-1.15, 1.15]) { const L = Math.hypot(q[0] - p[0], q[1] - p[1]), n = [-(q[1] - p[1]) / L * o, (q[0] - p[0]) / L * o]; k.bar(cream, [p[0] + n[0], y[0] + .7, p[1] + n[1]], [q[0] + n[0], y[1] + .7, q[1] + n[1]], .12, 1.5); for (let i = 0; i <= Math.ceil(L / 2.4); i++) { const f = i / Math.ceil(L / 2.4); k.box(cream, p[0] + (q[0] - p[0]) * f + n[0], y[0] + (y[1] - y[0]) * f + 1.7, p[1] + (q[1] - p[1]) * f + n[1], .14, 1.4, .14, A); } } };
    const c1 = at(89, -6.3), c2 = at(89, 5.6), d1 = at(76, -6.3), d2 = at(76, 5.6), e1 = at(89, -7.5), e2 = at(89, 6.8);
    for (const [p, q, y] of [[e1, e2, [Y, Y]], [c1, d1, [Y, y0 + 1.2]], [c2, d2, [Y, y0 + 1.2]]]) { wall(p, q, y); k.bar(conc, [p[0], y[0] - .15, p[1]], [q[0], y[1] - .15, q[1]], 2.3, .3); k.bar(cream, [p[0], y[0] + 2.5, p[1]], [q[0], y[1] + 2.5, q[1]], 2.8, .16); }
    for (const p of [c1, c2]) k.box(cream, p[0], (y0 + Y) / 2, p[1], .5, Y - y0, .5, A); }
  // the public footbridge north-west of the station, a brown band in the photo
  { const p = [190, 47], q = [163, 84], L = Math.hypot(q[0] - p[0], q[1] - p[1]), u = [(q[0] - p[0]) / L, (q[1] - p[1]) / L], a = -Math.atan2(u[1], u[0]), Y = y0 + 6.6, mx = (p[0] + q[0]) / 2, mz = (p[1] + q[1]) / 2;
    k.box(conc, mx, Y - .3, mz, L, .6, 4.2, a); for (const o of [-2.1, 2.1]) { k.box(brown, mx - u[1] * o, Y + .62, mz + u[0] * o, L, 1.25, .14, a); k.box(cream, mx - u[1] * o, Y - .35, mz + u[0] * o, L, .5, .2, a); }
    for (const f of [.04, .42, .96]) for (const o of [-1.3, 1.3]) { const x = p[0] + (q[0] - p[0]) * f - u[1] * o, z = p[1] + (q[1] - p[1]) * f + u[0] * o, g = groundHeight(x, z); k.box(conc, x, (g + Y - .6) / 2, z, .7, Y - .6 - g, .7, a); } }
  scene.add(k.done(patch));
  return { train: { update(t, f) { const on = f.trainAt != null && f.cam.dist < 5000; way.set.forEach(c => { c.visible = on; }); for (const w of ways) w.g.visible = f.cam.dist < 6000; if (on) way.place(S0 + f.trainAt, 0); } } };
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
  yotsuya: { surveys: ['suga', 'shina'], build(c) { buildStairs(c); buildFootbridge(c); return {}; },
    noTree: (x, z) => { const [s, t] = ST(x, z); const bx = x + 248, bz = z - 653, bd = Math.hypot(bx, bz); if (bd < 95 && (-.27 * bx - .963 * bz) / bd > .89) return true;      // the line of sight to the footbridge
      return s > -34 && s < 19 && t > T0 - 1.2 && t < T1 + 1.6 || Math.hypot(x + 248, z - 653) < 26 && Math.abs((x + 248.5) * .394 + (z - 653.5) * .919) < 5; },
    carve(meta, h) { if (meta.name !== 'sv_suga') return; const r = meta.rect; for (let j = 0; j < meta.gh; j++) for (let i = 0; i < meta.gw; i++) { const x = r[0] + (r[2] - r[0]) * i / (meta.gw - 1), z = r[1] + (r[3] - r[1]) * j / (meta.gh - 1), [s, t] = ST(x, z); if (s > 2.6 && s < 18 && t > T0 - .3 && t < T1 + .3) h[j * meta.gw + i] = Math.min(h[j * meta.gw + i], prof(s) - .45); } } },
  hida: { surveys: [], tracks: true, build: buildHida },
  koumi: { surveys: [], lake: true, build: () => ({}) },
};
