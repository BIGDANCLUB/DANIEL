// Things that belong to Hakone: ropeway, volcanic steam, the light over the mountains, the mountain railway and Hakone-Yumoto Station.
import * as THREE from 'three';
import { buildGondola, buildTower, buildStation as buildRopeStation, buildRope } from './models/ropeway.js';
import { buildCar, buildCatenaryPole } from './models/train.js';
import { CURV, SKY_GLSL } from './look.js';

function adopt(obj, patch) { const seen = new Set(); obj.traverse(m => { if (!m.isMesh) return; m.castShadow = m.receiveShadow = true; for (const a of Array.isArray(m.material) ? m.material : [m.material]) if (!seen.has(a) && !a.userData.done) { seen.add(a); a.userData.done = 1; patch(a); } }); return obj; }
const clone = (g, patch) => adopt(g, patch);

// ---------------------------------------------------------------- Hakone Ropeway across Owakudani
// Supports: station and first two towers from the survey (cabins in the point cloud gave the sag); the others stand on the mapped line at an assumed height.
export function buildRopeway({ scene, groundHeight, patch, polyline, sc }) {
  const g = new THREE.Group(); scene.add(g); const west = polyline(sc.rail.ropeway[0]), N = [];
  for (const s of [1100, 1450, 1800, 2150]) { const p = west.at(s); N.unshift([p.x, groundHeight(p.x, p.z) + 27, p.z, 27]); }
  N.push([-935, groundHeight(-935, -495) + 8.5, -495, 0], [-383, groundHeight(-383, -593) + 21, -593, 21], [-20, groundHeight(-20, -651) + 25, -651, 25], [470, groundHeight(470, -732) + 24, -732, 24]);
  const pts = [], cum = [0]; for (let i = 0; i < N.length - 1; i++) { const a = N[i], b = N[i + 1], L = Math.hypot(b[0] - a[0], b[2] - a[2]), sag = L * L / 13500, n = Math.ceil(L / 8); for (let k = i ? 1 : 0; k <= n; k++) { const f = k / n; pts.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f - 4 * sag * f * (1 - f), a[2] + (b[2] - a[2]) * f]); } }
  const line = polyline(pts), steel = new THREE.MeshStandardMaterial({ color: 0x3a3f44, roughness: .5, metalness: .6 }); steel.userData.done = 1; patch(steel);
  const side = (p, o) => { const L = Math.hypot(p.dx, p.dz) || 1; return [p.x - p.dz / L * o, p.y, p.z + p.dx / L * o]; };
  for (const o of [-5.4, -4.6, 4.6, 5.4]) g.add(adopt(new THREE.Mesh(buildRope(pts.map((_, i) => side(line.at(line.cum[i]), o)), .045), steel), patch));
  for (let i = 1; i < N.length; i++) { const n = N[i], a = N[i - 1], b = N[Math.min(i + 1, N.length - 1)], h = Math.atan2(b[0] - a[0], b[2] - a[2]), q = n[3] ? buildTower(n[3]) : buildRopeStation(); q.position.set(n[0], n[1] - (n[3] || 8.5), n[2]); q.rotation.y = h; g.add(clone(q, patch)); }
  const cabins = []; for (let i = 0; i < 26; i++) { const c = clone(buildGondola(), patch); g.add(c); cabins.push(c); }
  const place = (c, s, o, t, i) => { const p = line.at(s), q = side(p, o); c.position.set(...q); c.rotation.set(0, Math.atan2(p.dx, p.dz) + (o > 0 ? Math.PI : 0), Math.sin(t * .9 + i * 2.1) * .012); };
  const L = line.length, sW = line.nearest(-585, -557), sE = line.nearest(-540, -565);      // one cabin each way passes the camera around second 41
  return { line, side, cabins, update(t, f) { const on = f.cam.dist < 6000; g.visible = on; if (!on) return; const half = cabins.length / 2, gap = L / half; cabins.forEach((c, i) => { const o = i < half ? 5 : -5, s = o > 0 ? sW - (t - 40.4) * 5 + i * gap : sE + (t - 41.0) * 5 + (i - half) * gap; place(c, (s % L + L) % L, o, t, i); }); } };
}

// ---------------------------------------------------------------- steam from the fumaroles
export function buildSteam({ scene, groundHeight, SUN_POWER, SUN_COLOR }) {
  const vents = [[-702, -338, 1.25], [-736, -462, 1], [-748, -276, 1.1], [-676, -404, .8], [-722, -226, .9], [-660, -300, .7], [-1062, -270, .8], [-770, -380, .7], [-622, -462, .8], [-650, -528, .7]], per = 26, pos = [], par = [];
  for (const [i, [x, z, s]] of vents.entries()) for (let k = 0; k < per; k++) { const r = n => { const v = Math.sin(i * 57.3 + k * 91.7 + n * 13.1) * 43758.5453; return v - Math.floor(v); }; const a = r(1) * 6.28, d = r(2) * 16 * s, px = x + Math.cos(a) * d, pz = z + Math.sin(a) * d; pos.push(px, groundHeight(px, pz) + 1, pz); par.push((k + r(3)) / per, s * (.75 + .5 * r(4)), r(5), r(6)); }
  const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('aP', new THREE.InstancedBufferAttribute(new Float32Array(pos), 3)); g.setAttribute('aQ', new THREE.InstancedBufferAttribute(new Float32Array(par), 4)); g.instanceCount = pos.length / 3;
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: { value: 0 }, uCurv: { value: CURV }, uSunC: { value: new THREE.Vector3(SUN_COLOR.r, SUN_COLOR.g, SUN_COLOR.b).multiplyScalar(SUN_POWER) } },
    vertexShader: `attribute vec3 aP; attribute vec4 aQ; uniform float uT, uCurv; varying vec2 vQ; varying vec4 vS; varying float vA; varying vec3 vR, vU, vV;
      void main() { float life = 13.0, a = fract(uT / life + aQ.x), rise = 78.0 * aQ.y * pow(a, 0.80), r = (3.0 + 30.0 * pow(a, 0.75)) * aQ.y;
        vec3 c = aP + vec3(0.0, rise, 0.0) + vec3(0.80, 0.0, -0.45) * (62.0 * a * a + 6.0 * a * sin(uT * 0.4 + aQ.z * 6.28)); c.y -= dot(c.xz, c.xz) * uCurv;
        vec3 R = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]), Up = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]); vR = R; vU = Up; vV = normalize(cameraPosition - c);
        vA = smoothstep(0.0, 0.10, a) * pow(1.0 - a, 1.35); vQ = position.xy; vS = vec4(aQ.zw * 40.0, a, aQ.w); gl_Position = projectionMatrix * viewMatrix * vec4(c + (R * position.x + Up * position.y) * r, 1.0); }`,
    fragmentShader: `varying vec2 vQ; varying vec4 vS; varying float vA; varying vec3 vR, vU, vV; uniform vec3 uSunC; uniform float uT; ${SKY_GLSL}
      float h(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
      float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
      float fb(vec2 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a * n(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 1.7; a *= 0.5; } return s; }
      float dens(vec2 q) { vec2 p = q * 1.5 + vS.xy + vec2(0.0, -uT * 0.10); float f = fb(p + 0.9 * fb(p * 0.8 + 3.0)); return smoothstep(0.28, 0.80, f + 0.42 * (1.0 - dot(q, q)) - 0.16) * smoothstep(1.0, 0.45, length(q)); }
      void main() { float d = dens(vQ); if (d < 0.004) discard; vec2 g = vec2(dens(vQ + vec2(0.07, 0.0)) - d, dens(vQ + vec2(0.0, 0.07)) - d); vec2 b = vQ * 0.75 - g * 2.2; vec3 N = normalize(vR * b.x + vU * b.y + vV * 0.75);
        float l = 0.42 + 0.58 * clamp(dot(N, SUN) * 0.6 + 0.4, 0.0, 1.0), fwd = pow(max(dot(-vV, SUN), 0.0), 5.0); vec3 c = uSunC * (0.19 * l + 0.18 * fwd * (1.0 - d * 0.5)) + skyBase(vec3(0.0, 1.0, 0.0)) * 0.20 + vec3(0.22, 0.21, 0.20);
        gl_FragColor = vec4(c, d * vA * 0.62); }` });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = 8; scene.add(mesh);
  return { update(t, f, cam) { mesh.visible = cam.position.distanceTo(new THREE.Vector3(-720, 960, -340)) < 7000; m.uniforms.uT.value = t + 40; } };
}

// ---------------------------------------------------------------- light from Mt. Futago to the city: an arc, because the central peaks stand in the way
export function buildBeam({ scene, groundHeight }) {
  const A = [1627.5, groundHeight(1627.5, 3631.6) + 14, 3631.6], B = [-2200, groundHeight(-2200, -2950) + 230, -2950], n = 160, P = i => { const f = i / n; return new THREE.Vector3(A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f + 4 * 830 * f * (1 - f), A[2] + (B[2] - A[2]) * f); };
  const curve = new THREE.CatmullRomCurve3([...Array(n + 1).keys()].map(P)), g = new THREE.TubeGeometry(curve, 260, 1, 12, false), mk = (w, k, order) => { const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.FrontSide, uniforms: { uHead: { value: 0 }, uTail: { value: 0 }, uA: { value: 0 }, uW: { value: w }, uK: { value: k }, uT: { value: 0 }, uCurv: { value: CURV } },
    vertexShader: 'uniform float uW, uCurv; varying float vF; varying vec3 vN, vV; void main() { vF = uv.x; float d = distance(cameraPosition, position); vec3 p = position + normal * uW * clamp(d / 1500.0, 0.10, 6.0); vN = normal; vV = normalize(cameraPosition - p); p.y -= dot(p.xz, p.xz) * uCurv; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0); }',
    fragmentShader: 'uniform float uHead, uTail, uA, uK, uT; varying float vF; varying vec3 vN, vV; void main() { if (vF > uHead || vF < uTail) discard; float e = pow(abs(dot(normalize(vN), vV)), uK > 1.0 ? 0.6 : 2.4), h = 1.0 + 5.0 * exp(-(uHead - vF) * 60.0) * step(uHead, 0.999), s = 0.85 + 0.15 * sin(vF * 240.0 - uT * 40.0); gl_FragColor = vec4(mix(vec3(0.25, 0.55, 1.6), vec3(2.6, 2.9, 3.4), uK > 1.0 ? e : 0.12) * e * h * s * uA * (uK > 1.0 ? 2.2 : 0.55), 1.0); }' });
    const q = new THREE.Mesh(g, m); q.frustumCulled = false; q.renderOrder = order; scene.add(q); return q; }, tubes = [mk(13, .5, 14), mk(3.4, 2, 15)];
  return { from: A, to: B, at: f => P(f * n), update(t, f) { const b = f.beam; for (const q of tubes) { q.visible = !!b && b.alpha > .01; if (b) Object.assign(q.material.uniforms, { uHead: { value: b.head }, uTail: { value: b.tail || 0 }, uA: { value: b.alpha }, uT: { value: t } }); } } };
}

// ---------------------------------------------------------------- the railway along the Hayakawa valley (line from the national map, heights from the survey)
export function buildRailway({ scene, groundHeight, patch, std, polyline, sc }) {
  const raw = sc.rail.tozan.map(p => polyline(p)).find(l => { const p = l.at(l.nearest(6700, 745)); return Math.hypot(p.x - 6700, p.z - 745) < 30; }), y = raw.pts.map(([x, , z]) => groundHeight(x, z) + .25), n = y.length;
  let s = y.slice(); for (let k = 0; k < 14; k++) s = s.map((v, i) => (s[Math.max(i - 1, 0)] + v * 2 + s[Math.min(i + 1, n - 1)]) / 4); const line = polyline(raw.pts.map(([x, , z], i) => [x, s[i], z])), g = new THREE.Group(), S0 = line.nearest(6690, 750), TOP = .32, dirn = line.at(S0 + 60).x > line.at(S0).x ? 1 : -1;      // trainAt < 0: still coming down the valley from the west

  const ribbon = (a, b, off, w, dy, mat) => { const pos = [], idx = [], m = Math.ceil((b - a) / 4); for (let i = 0; i <= m; i++) { const p = line.at(a + (b - a) * i / m), L = Math.hypot(p.dx, p.dz), nx = -p.dz / L, nz = p.dx / L; for (const e of [-1, 1]) pos.push(p.x + nx * (off + e * w / 2), p.y + dy, p.z + nz * (off + e * w / 2)); if (i < m) { const q = i * 2; idx.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } }
    const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); G.setIndex(idx); g.add(new THREE.Mesh(G, mat)); };
  const bed = std({ color: 0x6f665c }), rail = std({ color: 0x9a918a, roughness: .4, metalness: .6 }), wood = std({ color: 0x5b534b }), a = Math.max(S0 - 900, 2), b = Math.min(S0 + 700, line.length - 2), M = new THREE.Matrix4(), q = [];
  ribbon(a, b, 0, 3.4, .08, bed); for (const o of [-.7175, .7175]) ribbon(a, b, o, .09, TOP, rail); for (let k = a; k < b; k += .66) { const p = line.at(k); q.push([p.x, p.y + .13, p.z, Math.atan2(p.dx, p.dz)]); }
  const sl = new THREE.InstancedMesh(new THREE.BoxGeometry(2.4, .14, .22), wood, q.length); q.forEach((v, i) => sl.setMatrixAt(i, M.makeRotationY(v[3]).setPosition(v[0], v[1], v[2]))); sl.frustumCulled = false; g.add(sl);
  for (let k = a + 20; k < b - 20; k += 42) { if (Math.abs(k - S0) < 75) continue; const p = line.at(k), o = buildCatenaryPole(42); o.position.set(p.x, p.y + TOP, p.z); o.rotation.y = Math.atan2(p.dx, p.dz); g.add(o); }
  scene.add(adopt(g, patch)); const cars = ['rear', 'none', 'front'].map(cab => { const c = adopt(buildCar({ cab }), patch); scene.add(c); return c; });
  return { line, S0, update(t, f) { const on = f.trainAt != null, at = S0 + dirn * (f.trainAt || 0); g.visible = f.cam.dist < 4000; cars.forEach((c, i) => { c.visible = on; if (!on) return; const s = at + (i - 1) * 15.4, u = line.at(s - 4), v = line.at(s + 4); c.position.set((u.x + v.x) / 2, (u.y + v.y) / 2 + TOP, (u.z + v.z) / 2); c.rotation.set(-Math.atan2(v.y - u.y, 8), Math.atan2(v.x - u.x, v.z - u.z), 0, 'YXZ'); }); } };
}

// ---------------------------------------------------------------- Hakone-Yumoto Station: outline and roof heights measured, facade assumed
export function buildStation({ scene, patch, std, sv, slots, material }) {
  const all = sv.find(s => s.area === 'yumoto').buildings, find = (x, z, ar) => all.reduce((b, q) => { const c = q.ring.reduce((s, p) => [s[0] + p[0] / q.ring.length, s[1] + p[1] / q.ring.length], [0, 0]), d = Math.hypot(c[0] - x, c[1] - z) + Math.abs(q.area - ar) / 20; return d < b.d ? { d, q } : b; }, { d: 1e9 }).q;
  const main = find(6688, 748, 1742), roof = find(6745, 706, 2518), deck = find(6681, 791, 350), g = new THREE.Group(), y0 = main.ground, box = new THREE.BoxGeometry(1, 1, 1);
  const inside = (r, x, z) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if ((r[i][1] > z) !== (r[j][1] > z) && x < (r[j][0] - r[i][0]) * (z - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c; };
  const slab = (ring, top, th, mat, grow = 0) => { const cx = ring.reduce((s, p) => s + p[0], 0) / ring.length, cz = ring.reduce((s, p) => s + p[1], 0) / ring.length, sh = new THREE.Shape(ring.map(([x, z]) => { const d = Math.hypot(x - cx, z - cz) || 1; return new THREE.Vector2(x + (x - cx) / d * grow, z + (z - cz) / d * grow); })), e = new THREE.ExtrudeGeometry(sh, { depth: th, bevelEnabled: false }); e.rotateX(Math.PI / 2); e.translate(0, top, 0); const m = new THREE.Mesh(e, mat); g.add(m); return m; };
  const metal = std({ map: slots.metalRoof.map, normalMap: slots.metalRoof.normalMap, color: 0xc9ccd0, roughness: .45, metalness: .3 }), brown = std({ color: 0x6b5a52, roughness: .55, metalness: .2 }), cream = std({ color: 0xd9cdb8, roughness: .8 }), dark = std({ color: 0x24262a, roughness: .7 }), louver = std({ color: 0x7b4a2c, roughness: .7 }), glass = std({ color: 0x5c7078, roughness: .07, metalness: .25, envMapIntensity: 1.5 }), frame = std({ color: 0x3b3e42, roughness: .45, metalness: .5 }), conc = std({ color: 0xb4b0a8, roughness: .9 });
  const items = new Map(), put = (mat, x, y, z, sx, sy, sz, a) => { (items.get(mat) || items.set(mat, []).get(mat)).push([x, y, z, sx, sy, sz, a]); };
  const wall = (ring, f) => ring.forEach((p, i) => { const q = ring[(i + 1) % ring.length], dx = q[0] - p[0], dz = q[1] - p[1], L = Math.hypot(dx, dz); if (L > .6) f(p, [dx / L, dz / L], L, -Math.atan2(dz, dx)); });
  // main building: open ground floor, glazed concourse, big metal roof with skylights
  slab(main.ring, main.eave + .35, .55, metal, 1.1); slab(main.ring, y0 + 5.3, .6, conc, .1); slab(main.ring, main.eave - .3, main.eave - .3 - y0 - 5.2, glass, -.35); slab(main.ring, y0 + 4.8, 4.8, dark, -2.4);
  wall(main.ring, (p, u, L, a) => { const n = Math.max(1, Math.round(L / 1.9)), h = main.eave - y0 - 5.6; for (let i = 0; i <= n; i++) { const s = L * i / n; put(frame, p[0] + u[0] * s, y0 + 5.3 + h / 2, p[1] + u[1] * s, .09, h, .22, a); if (i % 4 === 0) put(conc, p[0] + u[0] * s, y0 + 2.4, p[1] + u[1] * s, .55, 4.8, .55, a); }
    for (const e of [.33, .66]) put(frame, p[0] + u[0] * L / 2, y0 + 5.3 + h * e, p[1] + u[1] * L / 2, L, .10, .18, a); if (L > 9) for (let s = 1; s < L - 1; s += .42) if (Math.floor(s / 6) % 2 === 0) put(louver, p[0] + u[0] * s, y0 + 5.3 + h * .83, p[1] + u[1] * s, .10, h * .3, .34, a); });
  const ax = Math.atan2(774.25 - 734.62, 6681.92 - 6716.54); for (let i = 0; i < 4; i++) put(glass, 6680 + i * 3.4, main.eave + .55, 746 + i * 4.4 - 6, 11, .5, 1.5, .8); for (let i = 0; i < 3; i++) put(conc, 6704 + i * 1.6, main.eave + 1.1, 729 - i * 1.5, 3.4, 1.5, 2.6, -ax);
  // platform roofs on two rows of posts, platforms below
  slab(roof.ring, roof.eave, .35, brown); const R = roof.ring, xs = R.map(p => p[0]), zs = R.map(p => p[1]); for (let x = Math.min(...xs); x < Math.max(...xs); x += 5) for (let z = Math.min(...zs); z < Math.max(...zs); z += 5) if ([[2, 2], [-2, 2], [2, -2], [-2, -2]].every(([i, j]) => inside(R, x + i, z + j)) && (Math.round(x / 5) + Math.round(z / 5)) % 2 === 0) put(frame, x, (roof.eave + roof.ground) / 2, z, .22, roof.eave - roof.ground, .22, 0);
  // pedestrian deck with its own light roof
  slab(deck.ring, y0 + 5.2, .5, cream); slab(deck.ring, y0 + 8.4, .22, cream, .2); wall(deck.ring, (p, u, L, a) => { for (let s = .5; s < L; s += 4.2) { put(frame, p[0] + u[0] * s, y0 + 6.8, p[1] + u[1] * s, .14, 3.2, .14, a); put(conc, p[0] + u[0] * s, y0 + 2.3, p[1] + u[1] * s, .4, 4.8, .4, a); } put(glass, p[0] + u[0] * L / 2, y0 + 5.75, p[1] + u[1] * L / 2, L, 1.1, .05, a); put(frame, p[0] + u[0] * L / 2, y0 + 6.32, p[1] + u[1] * L / 2, L, .07, .09, a); });
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), S = new THREE.Vector3();
  for (const [mat, l] of items) { const m = new THREE.InstancedMesh(box, mat, l.length); l.forEach((v, i) => m.setMatrixAt(i, M.compose(P.set(v[0], v[1], v[2]), Q.setFromAxisAngle(up, v[6]), S.set(v[3], v[4], v[5])))); g.add(m); }
  scene.add(adopt(g, patch)); return { update(t, f, cam) { g.visible = Math.hypot(cam.position.x - 6690, cam.position.z - 748) < 6000; } };
}
