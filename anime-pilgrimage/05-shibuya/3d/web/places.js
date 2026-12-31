// What is special about each region: survey tiles, where no tree may stand, the zebra crossings and the people on them.
import * as THREE from 'three';

// the five crossings of the scramble, read off the survey photo: from, to (the way people walk), width in metres
export const ZEBRA = [[[4.3, -18.5], [19.1, -17.6], 9], [[-3.5, -13.6], [12.8, 12.8], 9.5], [[24.3, -5.6], [22.3, 11.5], 7.6], [[-24.6, -11.2], [-26.8, 6.4], 6.8], [[-18.8, 15.2], [9.2, 20.0], 6.4]];

// the roadway around the scramble, as in crossing_paint.py
const ROAD = [[17, -100], [13, -60], [9, -40], [6, -24], [5, -13], [-20, -13], [-42, -14], [-78, -14], [-100, -10], [-100, 3], [-80, 1], [-42, 3], [-28, 7], [-21, 11], [-20, 18], [-27, 24], [-33, 52], [-40, 75], [1, 72], [2, 40], [0, 25], [9, 21], [19, 14], [28, 12], [55, 12.5], [100, 13], [100, 1], [55, 3], [30, 3], [24, -6], [20, -15], [21, -24], [25, -40], [29, -60], [36, -100]];
const onRoad = (x, z) => { let c = false; for (let i = 0, j = ROAD.length - 1; i < ROAD.length; j = i++) { const [a, b] = ROAD[i], [d, e] = ROAD[j]; if ((b > z) !== (e > z) && x < (d - a) * (z - b) / (e - b) + a) c = !c; } return c; };

function buildShibuya({ scene, groundHeight, std, patch, groundHook, load, build }) {
  // the painted ground (crossing_paint.py) lies just above the survey ground
  const tex = load(build + 'crossing.png'), pg = new THREE.PlaneGeometry(200, 200, 160, 160).rotateX(-Math.PI / 2), pp = pg.attributes.position; tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  for (let i = 0; i < pp.count; i++) pp.setY(i, groundHeight(pp.getX(i), pp.getZ(i)) + .06); pg.computeVertexNormals();
  const m = new THREE.Mesh(pg, patch(std({ map: tex, roughness: .72, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), { hook: groundHook })); m.receiveShadow = true; m.renderOrder = 2; scene.add(m);
  // cars waiting at the lights: plain boxes of our own, white lamps in front, red behind
  const live = new THREE.Group(); scene.add(live);
  const cars = [], line = (x, z, dx, dz, n, gap, seed) => { const L = Math.hypot(dx, dz); for (let i = 0; i < n; i++) cars.push([x + dx / L * i * gap, z + dz / L * i * gap, Math.atan2(-dx, -dz), seed + i * 7]); };
  line(11.0, -30, 9, -74, 8, 7.4, 1); line(13.6, -29.5, 9.3, -74, 8, 7.1, 2); line(-35, -7.4, -46, -1.5, 6, 7.2, 3); line(-35, -10.4, -46, -1.5, 5, 7.6, 4); line(34, 9.8, 60, 0, 6, 7.3, 5); line(-16, 40, -6, 22, 3, 8, 6);
  const box = (w, h, l, x, y, z) => new THREE.BoxGeometry(w, h, l).translate(x, y, z), fleet = (geo, mat, col) => { const q = new THREE.InstancedMesh(geo, mat, cars.length), M = new THREE.Matrix4(); cars.forEach(([x, z, a, s], i) => { M.makeRotationY(a).setPosition(x, groundHeight(x, z) + .08, z); q.setMatrixAt(i, M); if (col) q.setColorAt(i, new THREE.Color(...col[s % col.length])); }); q.castShadow = !!col; q.frustumCulled = false; live.add(q); };
  const paintC = [[.62, .62, .62], [.03, .03, .035], [.30, .31, .33], [.04, .06, .16], [.55, .53, .48], [.02, .02, .02]];
  fleet(box(1.72, .62, 4.4, 0, .62, 0), patch(std({ roughness: .3 }), { hook: groundHook }), paintC); fleet(box(1.5, .55, 2.3, 0, 1.18, -.15), patch(std({ roughness: .12, color: 0x101214 }), {}), [[1, 1, 1]]);
  const glow = (c, p) => patch(std({ color: 0, emissive: c, emissiveIntensity: p }), {});
  for (const s of [-1, 1]) { fleet(box(.36, .16, .06, s * .62, .68, 2.21), glow(0xfff0d8, 7)); fleet(box(.34, .14, .06, s * .64, .74, -2.21), glow(0xff1a10, 3.2)); }
  // big screens on the walls that face the crossing: only slow bands of coloured light, no picture, word or logo
  const screensG = new THREE.Group(); live.add(screensG);
  const clock = { value: 0 }, screens = [[1.5, -31.25, -15.75, -28.59, 14, 30], [-38.5, 20.75, -46.25, 11.12, 16, 30], [-2.75, -52.12, -15.02, -55.73, 26, 38]];
  const glass = patch(std({ color: 0x050505, roughness: .3, side: THREE.DoubleSide }), { hook: { key: 'screen', uniforms: { uClock: clock }, vert: '', move: '', frag: 'uniform float uClock;',
    colour: '{ float a = vWp.y * .11 + (vWp.x + vWp.z) * .05, t = uClock * .35; vec3 h = .5 + .5 * cos(6.2832 * (vec3(.02, .36, .62) + .16 * sin(a + t) + .10 * sin(a * 2.3 - t * 1.7))); totalEmissiveRadiance += mix(h, vec3(1.0), .22) * (1.15 + .35 * sin(a * 1.4 + t * 2.1)); }' } });
  for (const [ax, az, bx, bz, lo, hi] of screens) { const L = Math.hypot(bx - ax, bz - az), y = groundHeight((ax + bx) / 2, (az + bz) / 2), q = new THREE.Mesh(new THREE.BoxGeometry(L * .86, hi - lo, .5), glass); let nx = (bz - az) / L, nz = -(bx - ax) / L; if (nx * (ax + bx) + nz * (az + bz) > 0) { nx = -nx; nz = -nz; }
    q.position.set((ax + bx) / 2 + nx * .35, y + (lo + hi) / 2, (az + bz) / 2 + nz * .35); q.rotation.y = Math.atan2(nx, nz); screensG.add(q); }
  // people: plain figures (legs, coat, head) that cross while the light is green and wait at the kerb otherwise
  const body = new THREE.CapsuleGeometry(.21, .62, 3, 7).translate(0, 1.06, 0), legs = new THREE.CylinderGeometry(.15, .11, .8, 6).translate(0, .4, 0), head = new THREE.SphereGeometry(.115, 8, 6).translate(0, 1.62, 0);
  const W = 1150, n = 1900, rnd = (i, k) => { const v = Math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return v - Math.floor(v); }, coat = [[.05, .05, .06], [.10, .10, .11], [.22, .20, .18], [.07, .09, .16], [.30, .28, .25], [.18, .06, .05], [.45, .44, .42], [.09, .12, .09]];
  const mk = (geo, col) => { const q = new THREE.InstancedMesh(geo, patch(std({ roughness: .85 }), { hook: { ...groundHook, key: 'folk' } }), n); q.frustumCulled = false; q.castShadow = true; for (let i = 0; i < n; i++) q.setColorAt(i, new THREE.Color(...col(i))); live.add(q); return q; };
  const parts = [mk(body, i => coat[Math.floor(rnd(i, 1) * 8)]), mk(legs, i => coat[Math.floor(rnd(i, 2) * 4)]), mk(head, i => [[.42, .28, .20], [.04, .03, .03], [.10, .06, .04]][Math.floor(rnd(i, 3) * 2.6)])];
  const P = [...Array(W)].map((_, i) => { const z = ZEBRA[i % 5], back = rnd(i, 4) < .5, a = back ? z[1] : z[0], b = back ? z[0] : z[1], L = Math.hypot(b[0] - a[0], b[1] - a[1]); return { a, L, d: [(b[0] - a[0]) / L, (b[1] - a[1]) / L], side: (rnd(i, 5) - .5) * z[2] * 1.12, v: 1.05 + .55 * rnd(i, 6), start: -15 * rnd(i, 7), k: .93 + .13 * rnd(i, 8), ph: rnd(i, 9) * 6.28 }; });
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), V = new THREE.Vector3(), Sc = new THREE.Vector3(); const CYCLE = 34, GREEN = 21;
  const zones = [[8, 21, 50, 37, 5], [-18, -27, 4, -15, 2], [-42, 7, -29, 21, 2], [22, -24, 26, -9, 1], [-60, -23, -26, -16, 1]], pick = zones.flatMap((q, i) => Array(q[4]).fill(q));      // people standing or strolling on the pavements
  const still = [...Array(n - W)].map((_, i) => { const q = pick[i % pick.length], k = i + 5000; let x = q[0] + rnd(k, 1) * (q[2] - q[0]), z = q[1] + rnd(k, 2) * (q[3] - q[1]); if (onRoad(x, z)) z += 40; return { x, z, a: rnd(k, 3) * 6.28, r: rnd(k, 4) < .5 ? 0 : 1.5 + 2 * rnd(k, 5), k: .93 + .13 * rnd(k, 6) }; });
  function update(t) {
    still.forEach((p, i) => { const w = p.r ? t * .9 / p.r : 0, x = p.x + p.r * Math.cos(p.a + w), z = p.z + p.r * Math.sin(p.a + w), hide = onRoad(x, z) ? 0 : p.k; M.compose(V.set(x, groundHeight(x, z), z), Q.setFromAxisAngle(up, p.r ? -(p.a + w) : p.a), Sc.set(hide, hide, hide)); for (const q of parts) q.setMatrixAt(W + i, M); });
    const c = ((t % CYCLE) + CYCLE) % CYCLE;
    P.forEach((p, i) => { const walk = Math.max(0, Math.min(c, GREEN) - .4 - .7 * (i % 3)), s = Math.min(p.start + p.v * walk, p.L + 7 + 5 * rnd(i, 10)), u = c < GREEN ? s : p.L + 7 + 5 * rnd(i, 10), x = p.a[0] + p.d[0] * u - p.d[1] * p.side, z = p.a[1] + p.d[1] * u + p.d[0] * p.side, bob = Math.abs(Math.sin(t * 5.4 * p.v + p.ph)) * .035;
      M.compose(V.set(x, groundHeight(x, z) + bob, z), Q.setFromAxisAngle(up, Math.atan2(p.d[0], p.d[1])), Sc.set(p.k, p.k, p.k)); for (const q of parts) q.setMatrixAt(i, M); });
    for (const q of parts) q.instanceMatrix.needsUpdate = true;
  }
  update(0); return { live: { group: live }, folk: { update: t => { clock.value = t; update(t); } } };
}
export const PLACES = {
  shibuya: { surveys: ['core', 'miya', 'doge', 'jingu', 'mori', 'tocho', 'shin'], fine: (x, z) => Math.hypot(x, z) < 260, noTree: (x, z, h) => h < 2.6 || Math.hypot(x, z) < 34 || (Math.hypot(x, z) < 100 && (h < 5 || onRoad(x, z) || onRoad(x + 2, z) || onRoad(x - 2, z))) || Math.hypot(x - 140, z - 90) < 60, build: buildShibuya },
  // Sendai: map data only; no walkers, so the camera stays high
  sendai: { surveys: [], fine: () => false, noTree: (x, z, h) => h < 2.4, build: () => ({}) },
};
