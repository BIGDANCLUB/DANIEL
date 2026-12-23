// Aerial ropeway: buildGondola, buildTower, buildStation, buildRope. Metres, x east, y up, z south.
import * as THREE from 'three';

// ---------------------------------------------------------------- textures
// Periodic value noise; tile edges are sampled twice, so opposite borders are
// byte-identical. Relief and tile sizes are in metres.
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const mix = (a, b, t) => a + (b - a) * t;
const step = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
function hash(x, y) {
  let h = Math.imul(x + 317, 374761393) + Math.imul(y + 93, 668265263);
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
function noise(u, v, n, m = n, seed = 0) {
  const x = (u - Math.floor(u)) * n, y = (v - Math.floor(v)) * m;
  const i = Math.floor(x) % n, j = Math.floor(y) % m, k = (i + 1) % n, l = (j + 1) % m;
  const a = x - Math.floor(x), b = y - Math.floor(y), s = a * a * (3 - 2 * a), t = b * b * (3 - 2 * b), q = seed * 1013;
  return ((1 - s) * hash(i + q, j) + s * hash(k + q, j)) * (1 - t) + ((1 - s) * hash(i + q, l) + s * hash(k + q, l)) * t;
}
const fbm = (u, v, n, m = n, seed = 0) => noise(u, v, n, m, seed) * .53 + noise(u, v, n * 2, m * 2, seed + 1) * .27 + noise(u, v, n * 4, m * 4, seed + 2) * .2;
const linear = c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
const maps = new Map();
function surface(name, w, h, width, height, minByte, sample) {
  if (maps.has(name)) return maps.get(name);
  const albedo = new Uint8Array(w * h * 4), gloss = new Uint8Array(w * h * 4), normals = new Uint8Array(w * h * 4), relief = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x, [r, g, b, rough, z] = sample((x % (w - 1)) / (w - 1), (y % (h - 1)) / (h - 1), hash(x % (w - 1), y % (h - 1)));
    albedo[4 * i] = Math.round(clamp(r, minByte, 231)); albedo[4 * i + 1] = Math.round(clamp(g, minByte, 231)); albedo[4 * i + 2] = Math.round(clamp(b, minByte, 231)); albedo[4 * i + 3] = 255;
    gloss[4 * i + 1] = Math.round(255 * clamp(rough, .04, 1)); gloss[4 * i + 3] = 255;
    relief[i] = z;
  }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const dx = (relief[y * w + (x + w - 2) % (w - 1)] - relief[y * w + (x + 1) % (w - 1)]) * (w - 1) / (2 * width);
    const dy = (relief[((y + h - 2) % (h - 1)) * w + x] - relief[((y + 1) % (h - 1)) * w + x]) * (h - 1) / (2 * height);
    const k = 127.5 / Math.hypot(dx, dy, 1), i = 4 * (y * w + x);
    normals[i] = Math.round(127.5 + k * dx); normals[i + 1] = Math.round(127.5 + k * dy); normals[i + 2] = Math.round(127.5 + k); normals[i + 3] = 255;
  }
  const texture = (data, srgb) => {
    const t = new THREE.DataTexture(data, w, h);
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
    t.anisotropy = 8; t.name = name; t.needsUpdate = true;
    return t;
  };
  const result = { width, height, minByte, map: texture(albedo, true), roughnessMap: texture(gloss), normalMap: texture(normals) };
  maps.set(name, result);
  return result;
}

// ---------------------------------------------------------------- geometry
// Batches triangles by surface finish; the tint is a linear vertex colour
// limited so that texel x tint always stays inside 0.03 .. 0.80.
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function builder(styles) {
  const parts = new Map(), palette = new Map();
  let matrix = null, turnM = null, mirrored = false, ox = 0, oy = 0;
  function tone(kind, hex) {
    const key = kind + hex;
    if (!palette.has(key)) {
      const m = styles[kind].maps, low = .0302 / (m ? linear(m.minByte / 255) : 1);
      palette.set(key, new THREE.Color(hex).toArray().map(v => clamp(v * (m ? 1.18 : 1), Math.min(low, .799), .799)));
    }
    return palette.get(key);
  }
  function tri(kind, hex, a, b, c, na, nb, nc, uv) {
    if (matrix) {
      a = a.clone().applyMatrix4(matrix); b = b.clone().applyMatrix4(matrix); c = c.clone().applyMatrix4(matrix);
      if (na) { na = na.clone().applyMatrix3(turnM).normalize(); nb = nb.clone().applyMatrix3(turnM).normalize(); nc = nc.clone().applyMatrix3(turnM).normalize(); }
      if (mirrored) { [b, c] = [c, b]; [nb, nc] = [nc, nb]; if (uv) uv = [uv[0], uv[2], uv[1]]; }
    }
    const n = b.clone().sub(a).cross(c.clone().sub(a));
    if (n.lengthSq() < 1e-14) return;
    n.normalize();
    const st = styles[kind];
    let p = parts.get(kind);
    if (!p) parts.set(kind, p = { position: [], normal: [], uv: [], color: [] });
    const rgb = tone(kind, hex), w = st.maps?.width ?? 1, h = st.maps?.height ?? 1;
    const top = Math.abs(n.y) > .72, side = Math.abs(n.x) > Math.abs(n.z);
    [[a, na], [b, nb], [c, nc]].forEach(([q, m], i) => {
      m = m || n;
      p.position.push(q.x, q.y, q.z); p.normal.push(m.x, m.y, m.z); p.color.push(...rgb);
      if (uv) p.uv.push(uv[i][0] / w, uv[i][1] / h);
      else if (top) p.uv.push(q.x / w + ox, -q.z / h + oy);
      else p.uv.push((side ? -q.z * Math.sign(n.x) : q.x * Math.sign(n.z)) / w + ox + (side ? .37 : 0), q.y / h + oy);
    });
  }
  function quad(k, c, a, b, d, e, N, uv) {
    tri(k, c, a, b, d, N?.[0], N?.[1], N?.[2], uv && [uv[0], uv[1], uv[2]]);
    tri(k, c, a, d, e, N?.[0], N?.[2], N?.[3], uv && [uv[0], uv[2], uv[3]]);
  }
  // Same, but wound to face `out`.
  function facing(k, c, pts, out) {
    const n = pts[1].clone().sub(pts[0]).cross(pts[2].clone().sub(pts[0]));
    const p = n.dot(out) < 0 ? pts.slice().reverse() : pts;
    if (p.length === 3) tri(k, c, ...p); else quad(k, c, ...p);
  }
  // Decorrelate the texture phase of separate members.
  function scatter(p) { ox = hash(Math.round(p.x * 97), Math.round(p.z * 89)); oy = hash(Math.round(p.y * 83) + 11, Math.round(p.x * 71)); }
  function box(k, c, x, y, z, w, h, d, e = 0) {
    const H = [w / 2, h / 2, d / 2], C = [x, y, z];
    const pt = (s, ax) => V(...[0, 1, 2].map(i => C[i] + s[i] * (H[i] - (i === ax ? 0 : e))));
    const dir = (ax, s) => { const v = [0, 0, 0]; v[ax] = s; return V(...v); };
    for (let ax = 0; ax < 3; ax++) for (const s of [-1, 1]) {
      const i = (ax + 1) % 3, j = (ax + 2) % 3;
      facing(k, c, [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([p, q]) => { const t = []; t[ax] = s; t[i] = p; t[j] = q; return pt(t, ax); }), dir(ax, s));
      if (!e) continue;
      for (const r of [-1, 1]) {
        const mk = (q, a) => { const t = []; t[ax] = s; t[i] = r; t[j] = q; return pt(t, a); };
        facing(k, c, [mk(-1, ax), mk(1, ax), mk(1, i), mk(-1, i)], dir(ax, s).add(dir(i, r)));
      }
    }
    if (e) for (const a of [-1, 1]) for (const b of [-1, 1]) for (const q of [-1, 1]) facing(k, c, [0, 1, 2].map(i => pt([a, b, q], i)), V(a, b, q));
  }
  // rows[i][j]: j runs to the right and i upwards when seen from outside.
  function grid(k, c, rows, { closed = false, flat = false, flip = false, normals, uv } = {}) {
    const R = rows.length, n = rows[0].length, m = closed ? n : n - 1;
    let N = normals;
    if (!N && !flat) {
      N = rows.map(r => r.map(() => V(0, 0, 0)));
      for (let i = 0; i < R - 1; i++) for (let j = 0; j < m; j++) {
        const J = (j + 1) % n, q = rows[i + 1][J].clone().sub(rows[i][j]).cross(rows[i + 1][j].clone().sub(rows[i][J]));
        N[i][j].add(q); N[i][J].add(q); N[i + 1][j].add(q); N[i + 1][J].add(q);
      }
      N.forEach(r => r.forEach(q => q.normalize()));
    }
    for (let i = 0; i < R - 1; i++) for (let j = 0; j < m; j++) {
      const J = (j + 1) % n, col = typeof c === 'function' ? c(i, j) : c;
      const id = [[i, j], [i, J], [i + 1, J], [i + 1, j]], q = id.map(([a, b]) => rows[a][b]);
      let nn = N && id.map(([a, b]) => N[a][b]);
      let w = uv && [[i, j], [i, j + 1], [i + 1, j + 1], [i + 1, j]].map(([a, b]) => uv(a, b));
      if (flip) { q.reverse(); nn = nn && nn.map(v => v.clone().negate()).reverse(); w = w && w.reverse(); }
      quad(k, col, ...q, nn, w);
    }
  }
  const frame = (dir, up) => {
    const z = dir.clone().normalize();
    up = up || (Math.abs(z.y) < .97 ? V(0, 1, 0) : V(0, 0, 1));
    const x = up.clone().cross(z).normalize();
    return [x, z.clone().cross(x), z];
  };
  // Rectangular bar from a to b: w across, t in the `up` direction.
  function bar(k, c, a, b, w, t = w, up, caps = true) {
    scatter(a);
    const [x, y, z] = frame(b.clone().sub(a), up), L = a.distanceTo(b);
    const s = [[-1, -1], [1, -1], [1, 1], [-1, 1]], at = (p, [i, j]) => p.clone().addScaledVector(x, i * w / 2).addScaledVector(y, j * t / 2);
    for (let i = 0; i < 4; i++) {
      const j = (i + 1) % 4, l = i % 2 ? t : w;
      quad(k, c, at(a, s[i]), at(a, s[j]), at(b, s[j]), at(b, s[i]), null, [[ox, oy], [ox + l, oy], [ox + l, oy + L], [ox, oy + L]]);
    }
    if (caps) { quad(k, c, ...[3, 2, 1, 0].map(i => at(a, s[i]))); quad(k, c, ...s.map(q => at(b, q))); }
    ox = oy = 0;
  }
  // Thin plate given as its two faces only.
  function plate(k, c, a, b, w, up, t = .02) {
    const [x, y] = frame(b.clone().sub(a), up), p = (q, i, j) => q.clone().addScaledVector(x, i * w / 2).addScaledVector(y, j * t / 2);
    for (const j of [-1, 1]) facing(k, c, [p(a, -1, j), p(a, 1, j), p(b, 1, j), p(b, -1, j)], y.clone().multiplyScalar(j));
  }
  function tube(k, c, path, r, n = 8, caps = true) {
    scatter(path[0]);
    let x, y, rows = [], N = [], run = [0];
    path.forEach((p, i) => {
      const d = (path[i + 1] || p).clone().sub(path[i - 1] || p).normalize();
      if (!x) [x, y] = frame(d); else { y = d.clone().cross(x).normalize(); x = y.clone().cross(d); }
      const ring = Array.from({ length: n }, (_, j) => { const a = j * 2 * Math.PI / n; return x.clone().multiplyScalar(Math.cos(a)).addScaledVector(y, Math.sin(a)); });
      const rr = Array.isArray(r) ? r[i] : r;
      N.push(ring); rows.push(ring.map(v => p.clone().addScaledVector(v, rr)));
      if (i) run.push(run[i - 1] + p.distanceTo(path[i - 1]));
    });
    const R = Array.isArray(r) ? r[0] : r, a = ox, b = oy;
    grid(k, c, rows, { closed: true, normals: N, uv: (i, j) => [a + j / n * 2 * Math.PI * R, b + run[i]] });
    if (caps) for (let j = 2; j < n; j++) { const f = rows[0], l = rows.at(-1); tri(k, c, f[0], f[j], f[j - 1]); tri(k, c, l[0], l[j - 1], l[j]); }
    ox = oy = 0;
  }
  // Lathe around `axis`: profile of [distance, radius, tint and kind of the strip leading here].
  function turn(k, c, o, axis, prof, n = 16) {
    const [x, y, z] = frame(axis), dirs = Array.from({ length: n + 1 }, (_, j) => { const a = (j % n) * 2 * Math.PI / n; return x.clone().multiplyScalar(Math.cos(a)).addScaledVector(y, Math.sin(a)); });
    const at = (i, j) => o.clone().addScaledVector(z, prof[i][0]).addScaledVector(dirs[j], prof[i][1]);
    for (let i = 1; i < prof.length; i++) {
      const dd = prof[i][0] - prof[i - 1][0], dr = prof[i][1] - prof[i - 1][1], l = Math.hypot(dd, dr); if (l < 1e-6) continue;
      const nn = dirs.map(d => d.clone().multiplyScalar(dd / l).addScaledVector(z, -dr / l));
      for (let j = 0; j < n; j++) quad(prof[i][3] || k, prof[i][2] ?? c, at(i - 1, j), at(i - 1, j + 1), at(i, j + 1), at(i, j), [nn[j], nn[j + 1], nn[j + 1], nn[j]]);
    }
  }
  // Extrude a convex-or-not 2D outline (counter-clockwise, seen against the travel direction) from a to b.
  function prism(k, c, a, b, outline, up, caps = true) {
    const [x, y] = frame(b.clone().sub(a), up), at = (p, q) => p.clone().addScaledVector(x, q[0]).addScaledVector(y, q[1]), n = outline.length;
    for (let i = 0; i < n; i++) { const p = outline[i], q = outline[(i + 1) % n]; quad(k, c, at(a, p), at(a, q), at(b, q), at(b, p)); }
    if (caps) for (const f of THREE.ShapeUtils.triangulateShape(outline.map(q => new THREE.Vector2(...q)), [])) {
      const [i, j, l] = f.map(q => outline[q]), ccw = (j[0] - i[0]) * (l[1] - i[1]) - (j[1] - i[1]) * (l[0] - i[0]) > 0, [p, q] = ccw ? [j, l] : [l, j];
      tri(k, c, at(b, i), at(b, p), at(b, q)); tri(k, c, at(a, i), at(a, q), at(a, p));
    }
  }

  // --- work on a mapped surface S(u, v, d): u right, v up, d outwards.
  const E = 1e-3;
  const normalOf = (S, u, v, d) => S(u + E, v, d).sub(S(u - E, v, d)).cross(S(u, v + E, d).sub(S(u, v - E, d))).normalize();
  function patch(k, c, S, u0, u1, v0, v1, d = 0, nu = 1, nv = 1, flip = false) {
    const rows = [], N = [];
    for (let i = 0; i <= nv; i++) {
      const v = mix(v0, v1, i / nv), a = [], b = [];
      for (let j = 0; j <= nu; j++) { const u = mix(u0, u1, j / nu); a.push(S(u, v, d)); b.push(normalOf(S, u, v, d)); }
      rows.push(a); N.push(b);
    }
    grid(k, c, rows, { normals: N, flip });
  }
  // Rounded rectangle [u0,u1,v0,v1] with radius r, inset by e; m extra cuts along top and bottom.
  function loop([u0, u1, v0, v1], r, e = 0, nc = 4, m = 1) {
    u0 += e; u1 -= e; v0 += e; v1 -= e; r = Math.max(.002, r - e);
    const out = [], cs = [[u1 - r, v1 - r], [u0 + r, v1 - r], [u0 + r, v0 + r], [u1 - r, v0 + r]];
    cs.forEach(([cu, cv], q) => {
      for (let k = 0; k <= nc; k++) { const t = (q + k / nc) * Math.PI / 2; out.push([cu + r * Math.cos(t), cv + r * Math.sin(t)]); }
      if (q % 2 === 0) { const nx = cs[q + 1]; for (let k = 1; k < m; k++) out.push([mix(cu, nx[0], k / m), out.at(-1)[1]]); }
    });
    return out;
  }
  // Strip between two loops of equal length, A outside B (or A in front of B).
  function strip(k, c, S, A, da, B, db, flip = false, smooth = false) {
    const n = A.length;
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n, q = [S(...A[i], da), S(...A[j], da), S(...B[j], db), S(...B[i], db)];
      const N = smooth && [A[i], A[j], B[j], B[i]].map(p => normalOf(S, ...p, da));
      if (flip) { q.reverse(); if (N) N.forEach(v => v.negate()), N.reverse(); }
      quad(k, c, ...q, N || null);
    }
  }
  // Wall rectangle with a rounded opening (nc even, so that a vertex falls on each outer corner).
  function hole(k, c, S, [U0, U1, V0, V1], h, r, { d = 0, nc = 4, m = 1, flip = false } = {}) {
    const inner = loop(h, r, 0, nc, m), cu = [h[0] + r, h[1] - r], cv = [h[2] + r, h[3] - r];
    const outer = inner.map(([u, v]) => {
      if (u >= cu[0] - 1e-9 && u <= cu[1] + 1e-9) return [u, v > cv[0] ? V1 : V0];
      if (v >= cv[0] - 1e-9 && v <= cv[1] + 1e-9) return [u > cu[0] ? U1 : U0, v];
      const R = u > cu[1], T = v > cv[1], a = Math.abs(u - (R ? cu[1] : cu[0])), b = Math.abs(v - (T ? cv[1] : cv[0]));
      const x = R ? U1 : U0, y = T ? V1 : V0, x0 = R ? cu[1] : cu[0], y0 = T ? cv[1] : cv[0];
      return a >= b ? [x, mix(y0, y, b / a)] : [mix(x0, x, a / b), y];
    });
    strip(k, c, S, outer, d, inner, d, flip, true);
  }
  function at(m, fn) {
    const old = [matrix, turnM, mirrored];
    matrix = matrix ? matrix.clone().multiply(m) : m; turnM = new THREE.Matrix3().getNormalMatrix(matrix); mirrored = matrix.determinant() < 0;
    fn(); [matrix, turnM, mirrored] = old;
  }
  function finish(group) {
    let count = 0;
    for (const [name, p] of parts) {
      const st = styles[name], g = new THREE.BufferGeometry();
      for (const key of ['position', 'normal', 'uv', 'color']) g.setAttribute(key, new THREE.Float32BufferAttribute(p[key], key === 'uv' ? 2 : 3));
      const material = new THREE.MeshStandardMaterial({ roughness: st.rough, metalness: st.metal, vertexColors: true, ...st.opt });
      if (st.maps) { material.map = st.maps.map; material.normalMap = st.maps.normalMap; material.roughnessMap = st.maps.roughnessMap; }
      material.name = name;
      const mesh = new THREE.Mesh(g, material);
      mesh.name = name; mesh.castShadow = !material.transparent; mesh.receiveShadow = true;   // clear glass must not darken the interior
      g.computeBoundingBox(); g.computeBoundingSphere(); count += p.position.length / 9; group.add(mesh);
    }
    group.userData.triangles = count;
    return group;
  }
  return { tri, quad, facing, box, grid, bar, plate, tube, turn, prism, patch, loop, strip, hole, at, finish, normalOf };
}
const move = (x, y, z) => new THREE.Matrix4().makeTranslation(x, y, z);
const flipX = new THREE.Matrix4().makeScale(-1, 1, 1), flipZ = new THREE.Matrix4().makeScale(1, 1, -1);
const X = V(1, 0, 0), Y = V(0, 1, 0), Z = V(0, 0, 1), pm = [-1, 1];

// ---------------------------------------------------------------- finishes
function finishes() {
  const enamel = surface('enamel', 512, 512, 3.1, 3.1, 206, (u, v, g) => {
    const film = fbm(u, v, 5, 4, 1), run = Math.pow(noise(u, v, 96, 3, 4), 4) * noise(u, v, 11, 2, 5);
    const val = 227 - 9 * film - 13 * run + 2 * (g - .5);
    return [val, val - 1.2 * film - 3 * run, val - 2.5 * film - 7 * run, .27 + .13 * film + .16 * run, .0004 * noise(u, v, 40, 40, 2)];
  });
  // Industrial grey paint: chalking, rain streaks, scattered rust blooms with runs.
  const spots = Array.from({ length: 34 }, (_, i) => [hash(i, 501), hash(i, 502), .006 + .02 * hash(i, 503) ** 3, .06 + .2 * hash(i, 504)]);
  const weathered = surface('weathered', 512, 1024, 2, 4, 96, (u, v, g) => {
    const chalk = fbm(u, v, 5, 9, 11), streak = noise(u, v, 74, 4, 12) * noise(u, v, 23, 3, 13), grime = step(.5, .8, fbm(u, v, 3, 3, 15)) * .5;
    let rust = 0;
    for (const [a, b, r, l] of spots) {
      let x = Math.abs(u - a); x = Math.min(x, 1 - x) * 2; const y0 = ((b - v) % 1 + 1) % 1 * 4, y = Math.min(y0, 4 - y0), R = r * (1 + .9 * (noise(u, v, 61, 122, 17) - .3));
      rust = Math.max(rust, 1 - step(.45 * R, R, Math.hypot(x, y)), y0 < l ? .5 * (1 - step(0, .8 * R, x)) * (1 - y0 / l) : 0);
    }
    const val = 222 - 24 * chalk - 54 * streak * streak - 30 * grime + 5 * (g - .5);
    return [mix(val, 128, rust), mix(val - 1 - 4 * grime, 92, rust), mix(val - 4 - 10 * grime, 96, rust), .5 + .2 * chalk + .25 * rust + .1 * grime, .0005 * chalk + .0002 * g - .0004 * rust];
  });
  const zinc = surface('zinc', 512, 512, 1.6, 1.6, 120, (u, v, g) => {
    const n = 40, x = u * n, y = v * n; let best = 9, id = 0;
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
      const a = ((Math.floor(x) + i) % n + n) % n, b = ((Math.floor(y) + j) % n + n) % n;
      const d = Math.hypot(Math.floor(x) + i + hash(a, b + 700) - x, Math.floor(y) + j + hash(a + 700, b) - y); if (d < best) { best = d; id = hash(a + 31, b + 77); }
    }
    const st = fbm(u, v, 4, 4, 21), val = 196 + 13 * (id - .5) - 26 * st + 4 * (g - .5);
    return [val, val + .5, val, .42 + .1 * id + .22 * st, .0002 * st];
  });
  // Fair-faced concrete, 1.8 x 0.9 m shutter panels with tie holes and blowholes.
  const concrete = surface('concrete', 1024, 768, 3.6, 2.7, 100, (u, v, g) => {
    const px = u * 2, py = v * 3, i = Math.floor(px) % 2, j = Math.floor(py) % 3, fx = px - Math.floor(px), fy = py - Math.floor(py);
    const joint = Math.min(Math.min(fx, 1 - fx) * 1.8, Math.min(fy, 1 - fy) * .9), line = 1 - step(.002, .008, joint);
    const tie = Math.hypot((Math.abs(fx - .5) - .27) * 1.8, (Math.abs(fy - .5) - .26) * .9), dot = 1 - step(.012, .018, tie);
    const cloud = fbm(u, v, 6, 5, 31), blow = noise(u, v, 210, 158, 33) > .93 && noise(u, v, 24, 18, 34) > .45 ? 1 : 0, run = noise(u, v, 60, 3, 35) ** 3;
    const val = 190 + 12 * (hash(i + 3, j + 9) - .5) - 34 * cloud - 22 * run + 9 * (g - .5) - 34 * line - 52 * dot - 26 * blow;
    return [val, val - 2, val - 8, .8 + .12 * cloud, .0009 * cloud + .0003 * g - .003 * line - .006 * dot - .0015 * blow];
  });
  // Folded wall sheet, ribs every 0.3 m; courses joined every 2.4 m.
  const cladding = surface('cladding', 512, 512, 1.2, 4.8, 150, (u, v, g) => {
    const x = Math.abs((u * 4) % 1 - .5) * 2, lap = 1 - step(0, .003, Math.min(v % .5, .5 - v % .5)), st = fbm(u, v, 3, 5, 41), run = noise(u, v, 40, 3, 42) ** 3;
    const val = 226 - 12 * st - 18 * run - 30 * lap + 2 * (g - .5);
    return [val, val - 1, val - 4 * run - 3 * st, .34 + .14 * st + .1 * run, .03 * step(.52, .72, x) + .0006 * st - .002 * lap];
  });
  // Standing-seam roof, seams every 0.42 m running up the slope, cross welts staggered per tray.
  const seamed = surface('seamed', 1024, 1024, 4.2, 6, 140, (u, v, g) => {
    const q = u * 10, i = Math.floor(q) % 10, e = Math.min(q - Math.floor(q), 1 - q + Math.floor(q)) * .42, seam = 1 - step(.006, .014, e);
    const w = (v + (i % 2) * .5 + .11 * hash(i, 9)) % 1, welt = 1 - step(0, .0022, Math.min(w, 1 - w));
    const can = fbm(u, v, 20, 5, 51), st = fbm(u, v, 4, 5, 52), dirt = noise(u, v, 130, 3, 53) ** 3;
    const val = 217 + 12 * (hash(i, 88) - .5) - 13 * st - 20 * dirt - 14 * welt - 34 * (1 - step(.012, .034, e)) * (1 - .6 * seam) + 3 * (g - .5);
    return [val, val - 1, val - 3 - 8 * dirt, .3 + .22 * st + .16 * dirt, .026 * seam + .0028 * can + .003 * welt];
  });
  const timber = surface('timber', 768, 768, 1.44, 3, 110, (u, v, g) => {
    const q = u * 12, i = Math.floor(q) % 12, f = q - Math.floor(q), gap = 1 - step(.03, .075, Math.min(f, 1 - f)), t = hash(i, 61);
    const grain = noise(u, v, 150, 5, 62) * .6 + noise(u, v, 300, 9, 63) * .4, grey = fbm(u, v, 4, 3, 64);
    return [mix(214 - 26 * t, 196, grey * .6) - 26 * grain - 62 * gap, mix(196 - 28 * t, 188, grey * .6) - 28 * grain - 66 * gap, mix(176 - 30 * t, 178, grey * .6) - 28 * grain - 62 * gap + 3 * g, .66 + .2 * grain, -.014 * gap + .0006 * grain];
  });
  const grit = surface('grit', 512, 512, 2.3, 2.3, 120, (u, v, g) => {
    const st = fbm(u, v, 5, 5, 71), f = noise(u, v, 190, 190, 72), val = 205 - 38 * st - 18 * f + 12 * (g - .5);
    return [val, val - 1, val - 4, .74 + .16 * st, .0012 * f + .0005 * g];
  });
  const clear = { transparent: true, side: THREE.DoubleSide, depthWrite: false };
  return {
    Enamel: { rough: 1, metal: 0, maps: enamel }, Weathered: { rough: 1, metal: 0, maps: weathered }, Zinc: { rough: 1, metal: .72, maps: zinc },
    Concrete: { rough: 1, metal: 0, maps: concrete }, Cladding: { rough: 1, metal: .15, maps: cladding }, Seamed: { rough: 1, metal: .55, maps: seamed },
    Timber: { rough: 1, metal: 0, maps: timber }, Grit: { rough: 1, metal: 0, maps: grit },
    Frit: { rough: .16, metal: 0 }, Rubber: { rough: .82, metal: 0 }, Steel: { rough: .3, metal: .9 }, Trim: { rough: .42, metal: .1 }, Fabric: { rough: .88, metal: 0 },
    // A partly metallic film gives two-surface glass reflectance despite alpha blending.
    Glass: { rough: .045, metal: .85, opt: { opacity: .46, ...clear } },
    Glow: { rough: .5, metal: 0, opt: { emissive: 0xfff0d8, emissiveIntensity: 1.6 } },
  };
}

const ROPE = { half: .4, r: .027, haul: -.28 };    // track ropes at x = +-half, haul rope at x = 0
const grey = 0xb4babb, dark = 0x2b2f31, black = 0x1d2022, steel = 0xa9adad, white = 0xf4f2ec, warm = 0xa83206, amber = 0xe08a0c;

// ---------------------------------------------------------------- cabin
export function buildGondola() {
  const group = new THREE.Group(), B = builder(finishes());
  group.name = 'Gondola';
  const { box, bar, tube, turn, grid, patch, hole, strip, loop, at } = B;
  const floor = -5.6, A = 1.2, D = 1.5, R = .34, Ls = 2 * (D - R), Le = 2 * (A - R), arc = Math.PI * R / 2, P = 2 * (Ls + Le) + 4 * arc;
  const inset = v => v < .34 ? .13 * ((.34 - v) / .42) ** 2 : v > .74 ? .085 * ((v - .74) / 1.3) ** 1.4 : 0;
  // Perimeter from the middle of the door side (+x), anticlockwise in plan.
  const legs = [[Ls / 2, 'l', 0], [arc, 'a', 0], [Le, 'l', 1], [arc, 'a', 1], [Ls, 'l', 2], [arc, 'a', 2], [Le, 'l', 3], [arc, 'a', 3], [Ls / 2, 'l', 4]];
  function S(u, v, d) {
    let s = ((u % P) + P) % P; d -= inset(v);
    for (const [len, type, q] of legs) {
      if (s > len) { s -= len; continue; }
      const h = (q % 4) * Math.PI / 2, nx = Math.cos(h), nz = -Math.sin(h), tx = -Math.sin(h), tz = -Math.cos(h);
      const hw = q % 2 ? A - R : D - R, off = q % 2 ? D : A;              // half length and distance of this side
      if (type === 'l') { const t = q === 0 ? s : s - hw; return V(nx * (off + d) + tx * t, floor + v, nz * (off + d) + tz * t); }
      const a = h + s / R, cx = nx * (off - R) + tx * hw, cz = nz * (off - R) + tz * hw;
      return V(cx + Math.cos(a) * (R + d), floor + v, cz - Math.sin(a) * (R + d));
    }
    return V(A + d, floor + v, 0);
  }
  const doorW = .69, uEnd = Ls / 2 + arc + Le / 2, uFar = P / 2, uEnd2 = P - uEnd;
  // Belt line below the windows, continuous round the cabin except for the doorway.
  const runs = [[doorW, Ls / 2, 1], [Ls / 2, Ls / 2 + arc, 7], [Ls / 2 + arc, Ls / 2 + arc + Le, 1], [Ls / 2 + arc + Le, uFar - Ls / 2, 7], [uFar - Ls / 2, uFar + Ls / 2, 1],
    [uFar + Ls / 2, uFar + Ls / 2 + arc, 7], [uFar + Ls / 2 + arc, P - Ls / 2 - arc, 1], [P - Ls / 2 - arc, P - Ls / 2, 7], [P - Ls / 2, P - doorW, 1]];
  for (const [a, b, n] of runs) {
    for (const [v0, v1, k, c, m] of [[-.08, .06, 'Trim', dark, 1], [.06, .4, 'Enamel', warm, 4], [.4, .438, 'Enamel', white, 1], [.438, .472, 'Enamel', amber, 1], [.472, .74, 'Enamel', white, 1]]) patch(k, c, S, a, b, v0, v1, 0, n, m);
    patch('Enamel', white, S, a, b, 1.98, 2.09, 0, n, 1);
    patch('Trim', 0xcfcabf, S, a, b, 0, .74, -.06, n, 1, true);              // inner lining
    patch('Trim', 0xcfcabf, S, a, b, 1.96, 2.09, -.06, n, 1, true);
  }
  // Bonded glazing: black frit border, seal line, tinted pane.
  function window(U0, U1, u0, u1, m, mg, vent) {
    const rect = [U0, U1, .74, 1.98], h = [u0, u1, .8, 1.925], r = .1;
    hole('Frit', black, S, rect, h, r, { m, nc: 4 });
    const l0 = loop(h, r, 0, 4, m), l1 = loop(h, r, .018, 4, m);
    strip('Rubber', black, S, l0, 0, l1, -.05);
    patch('Glass', 0x9fb1b5, S, u0 + .005, u1 - .005, .805, 1.92, -.02, mg, 3);
    hole('Trim', 0x3a3e40, S, rect, h, r, { d: -.05, m, nc: 2, flip: true });
    if (vent) {                                                          // tilting vent pane
      const y = 1.6; patch('Frit', black, S, u0 + .02, u1 - .02, y - .014, y + .014, .012, m, 1);
      for (const e of [y - .018, y + .018]) patch('Rubber', black, S, u0 + .02, u1 - .02, e - .004, e + .004, .006, m, 1);
      for (const s of [.2, .8]) { const q = S(mix(u0, u1, s), y + .06, .012); box('Steel', steel, q.x, q.y, q.z, .05, .05, .05); }
    }
  }
  const c0 = Ls / 2 + arc / 2;                                            // mid corner
  window(c0, 2 * uEnd - c0, c0 + .055, 2 * uEnd - c0 - .055, 8, 14, false);
  window(P - 2 * uEnd + c0, P - c0, P - 2 * uEnd + c0 + .055, P - c0 - .055, 8, 14, false);
  const f0 = 2 * uEnd - c0, f1 = P - f0, fm = (f1 - f0) / 3;
  for (let i = 0; i < 3; i++) window(f0 + i * fm, f0 + (i + 1) * fm, f0 + i * fm + (i ? .025 : .055), f0 + (i + 1) * fm - (i < 2 ? .025 : .055), i === 1 ? 1 : 5, i === 1 ? 1 : 6, i !== 1);
  for (const s of pm) { const a = s > 0 ? doorW : P - c0, b = s > 0 ? c0 : P - doorW; window(a, b, a + (s > 0 ? .06 : .055), b - (s > 0 ? .055 : .06), 5, 6, false); }

  // Sliding double door on +x, hung outside the wall.
  const T = (u, v, d) => S(u, v, d + .05);
  for (const s of pm) {
    const a = s < 0 ? -doorW : .008, b = s < 0 ? -.008 : doorW, w = [a + .065, b - .065, .42, 1.9];
    for (const [v0, v1, c, m] of [[.03, .3, warm, 3], [.3, .328, white, 1], [.328, .356, amber, 1]]) patch('Enamel', c, T, a, b, v0, v1, 0, 1, m);
    hole('Frit', black, T, [a, b, .356, 2.0], w, .07, { nc: 4 });
    const l0 = loop(w, .07), l1 = loop(w, .07, .016);
    strip('Rubber', black, T, l0, 0, l1, -.05);
    patch('Glass', 0x9fb1b5, T, w[0], w[1], w[2], w[3], -.018, 1, 3);
    hole('Trim', 0x3a3e40, T, [a, b, .03, 2.0], w, .07, { d: -.045, nc: 2, flip: true });
    for (const e of [a, b]) { const c = Math.sign(e - (a + b) / 2), pts = [.03, .3, .7, 1.4, 2.0].map(v => [T(e, v, 0), T(e, v, -.06)]); for (let i = 1; i < 5; i++) B.facing('Rubber', black, [pts[i - 1][0], pts[i - 1][1], pts[i][1], pts[i][0]], V(0, 0, -c)); }
    tube('Steel', steel, [[.62, .0], [.62, .05], [1.3, .05], [1.3, 0]].map(([v, d]) => T(s * .105, v, d)), .012, 6);
    for (const u of [.18, .52]) { const q = T(s * u, 2.03, .012); box('Steel', steel, q.x, q.y, q.z, .05, .09, .07); }
  }
  { const q = S(0, 2.085, .05); box('Trim', 0x4a4f51, q.x, q.y, q.z, .1, .085, 2.56, .02); }                          // track cover
  { const q = S(0, .0, .03); box('Trim', 0x4a4f51, q.x, q.y, q.z, .09, .05, 2.5, .012); }
  box('Steel', steel, 1.2, floor + .0, 0, .16, .02, 1.36);                                                                     // sill plate

  // Roof shell: rolled edge, shallow crown.
  const N = 40, plan = (a, d, r, y, grow = 0) => Array.from({ length: N }, (_, i) => {
    const q = Math.floor(i / 10), t = (q + (i % 10) / 9) * Math.PI / 2, sx = q === 0 || q === 3 ? 1 : -1, sz = q < 2 ? -1 : 1;
    return V(sx * (a - r) + r * Math.cos(t), floor + y, sz * (d - r) - r * Math.sin(t));
  });
  const ro = [[.080, 2.09], [.052, 2.095], [.045, 2.115], [.06, 2.145], [.11, 2.185], [.2, 2.22], [.42, 2.255], [.7, 2.275], [.95, 2.282]].map(([e, y]) => plan(A - e, D - e, Math.max(.06, R - e), y));
  grid('Enamel', white, ro, { closed: true }); { const l = ro.at(-1), c = V(0, floor + 2.284, 0); l.forEach((p, i) => B.tri('Enamel', white, p, l[(i + 1) % N], c, Y, Y, Y)); }
  const under = plan(A - .13, D - .13, R - .13, -.08), deck = plan(A - .05, D - .05, R - .05, .0), ceil = plan(A - .09, D - .09, R - .09, 2.085);
  for (let i = 1; i < N - 1; i++) { B.tri('Trim', dark, under[0], under[i + 1], under[i]); B.tri('Grit', 0x7b7c7a, deck[0], deck[i], deck[i + 1]); B.tri('Trim', 0xddd8cc, ceil[0], ceil[i + 1], ceil[i]); }
  // Hatch, ventilators, gutter beads and lamp.
  for (const s of pm) for (const e of pm) box('Grit', 0x5b5f60, s * .24, floor + 2.29, e * 1.0, .3, .05, .56);        // anti-slip strips
  for (const e of pm) box('Enamel', 0xd9d8d2, 0, floor + 2.265, e * .56, 1.66, .06, .035);                                  // roof stiffeners
  box('Enamel', white, -.62, floor + 2.29, .72, .62, .1, .62, .025); box('Trim', dark, -.62, floor + 2.235, .72, .68, .06, .68, .015);
  for (const z of [.5, .94]) box('Steel', steel, -.93, floor + 2.3, z, .06, .06, .1, .01);
  for (const z of pm) box('Trim', 0xb9bdbb, .66, floor + 2.27, z * .86, .3, .09, .42, .03);
  for (const s of pm) tube('Trim', 0x8f9594, [V(s * .92, floor + 2.27, -1.12), V(s * .92, floor + 2.3, -1.02), V(s * .92, floor + 2.3, 1.02), V(s * .92, floor + 2.27, 1.12)], .016, 6);
  for (const z of [-.7, .7]) box('Glow', 0xd8d2c4, 0, floor + 2.065, z, .9, .03, .1);

  // Interior: benches for 18 around three sides, poles, grab rails.
  const cloth = 0x9a5a3c, shell = 0x6d7371;
  for (const s of pm) {
    box('Trim', shell, 0, floor + .22, s * 1.22, 1.9, .3, .34, .02);
    for (let i = 0; i < 4; i++) { const x = (i - 1.5) * .47; box('Fabric', cloth, x, floor + .42, s * 1.17, .45, .09, .43, .025); box('Fabric', cloth, x, floor + .66, s * 1.385, .43, .34, .06); }
    tube('Steel', steel, [V(.62, floor, s * .6), V(.62, floor + 2.08, s * .6)], .018, 6, false); tube('Steel', steel, [V(-.4, floor, s * .42), V(-.4, floor + 2.08, s * .42)], .018, 6, false);
    tube('Steel', steel, [V(-.85, floor + 1.92, s * .06), V(-.85, floor + 1.92, s * 1.25), V(.85, floor + 1.92, s * 1.25)], .014, 5, false);
  }
  box('Trim', shell, -.98, floor + .22, 0, .28, .3, 1.8, .02);
  for (let i = 0; i < 4; i++) { const z = (i - 1.5) * .46; box('Fabric', cloth, -.92, floor + .42, z, .42, .09, .44, .025); box('Fabric', cloth, -1.105, floor + .62, z, .05, .26, .42); }

  // Bumpers and side guide skids.
  for (const s of pm) {
    box('Rubber', black, 0, floor - .02, s * 1.44, 1.5, .11, .11, .03); box('Trim', dark, 0, floor - .1, s * .8, 1.7, .08, .12, .01);
    bar('Zinc', steel, V(s * 1.02, floor - .11, -1.15), V(s * 1.02, floor - .11, 1.15), .07, .07);
    for (const z of pm) turn('Rubber', black, V(s * 1.0, floor - .17, z * 1.02), Y, [[0, 0], [0, .06], [.06, .06], [.06, 0]], 7);
  }

  // Suspension frame on rubber mounts; goose-neck hanger clears the haul rope on the +x side.
  const f = floor + 2.42;
  for (const s of pm) {
    bar('Weathered', grey, V(s * .5, f, -.86), V(s * .5, f, .86), .1, .12, Y); bar('Weathered', grey, V(-.55, f, s * .3), V(.55, f, s * .3), .1, .12, Y);
    for (const z of pm) turn('Rubber', black, V(s * .5, floor + 2.24, z * .72), Y, [[0, .1], [.03, .1, steel, 'Zinc'], [.03, .062, steel, 'Zinc'], [.06, .078], [.13, .062]], 8);
  }
  const arm = [[.21, .32, .3], [.21, .0, .3], [.21, -.62, .28], [.195, -.8, .28], [.14, -1.0, .27], [.07, -1.18, .27], [.015, -1.36, .26], [0, -1.55, .26], [0, -2.5, .26], [0, -2.86, .34], [0, -3.12, .74]];
  const secs = arm.map(([x, y, w]) => { const t = .062, b = .02, q = w / 2; return [[-t, -q + b], [-t + b, -q], [t - b, -q], [t, -q + b], [t, q - b], [t - b, q], [-t + b, q], [-t, q - b]].map(([i, j]) => V(x + i, y, j)); });
  grid('Weathered', grey, secs.slice().reverse().map(r => r.slice().reverse()), { closed: true, flat: true });
  { const l = secs[0]; for (let i = 2; i < 8; i++) B.facing('Weathered', grey, [l[0], l[i - 1], l[i]], Y); }
  for (let i = 0; i < 6; i++) tube('Zinc', steel, [V(-.06, -1.45 - i * .28, .12), V(-.2, -1.45 - i * .28, .12), V(-.2, -1.45 - i * .28, -.12), V(-.06, -1.45 - i * .28, -.12)], .012, 4);
  tube('Rubber', black, [V(.075, -1.2, .06), V(.078, -1.6, .07), V(.074, -2.6, .07), V(.3, -3.0, .2), V(.36, -3.3, .35)], .012, 5);

  // Eight-wheel carriage: two rocker pairs per track rope, central beam, grips on the haul rope.
  const wy = ROPE.r + .165 - .012;
  for (const s of pm) {
    const x = s * ROPE.half;
    for (const e of pm) {
      for (const k of pm) {
        const o = V(x - .045, wy, e * .66 + k * .29);
        turn('Rubber', 0x25282a, o, X, [[.0, 0], [.0, .07, steel, 'Zinc'], [.012, .13, steel, 'Zinc'], [.0, .185, steel, 'Zinc'], [.034, .165, steel, 'Steel'], [.056, .165], [.09, .185, steel, 'Steel'], [.09, 0, steel, 'Zinc']], 14);
        box('Steel', steel, x, wy, o.z, .21, .05, .05);
      }
      for (const q of pm) {                                                       // cranked rocker plates
        const a = V(x + q * .083, 0, 0), b = V(x + q * .083 + .018, 0, 0), y = wy, z = e * .66;
        B.prism('Weathered', grey, a, b, [[-.36, y - .05], [-.22, y - .06], [-.1, y + .05], [.1, y + .05], [.22, y - .06], [.36, y - .05], [.36, y + .06], [.13, y + .22], [-.13, y + .22], [-.36, y + .06]].map(([u, v]) => [-(z + u), v]).reverse(), Y);
      }
      turn('Steel', steel, V(x - .12, wy + .13, e * .66), X, [[0, 0], [0, .045], [.24, .045], [.24, 0]], 8);
      box('Weathered', grey, x, wy + .235, e * .66, .15, .02, .3);
    }
    box('Weathered', grey, s * .27, wy + .13, .66, .24, .1, .13, .015); box('Weathered', grey, s * .27, wy + .13, -.66, .24, .1, .13, .015);
    // rope scrapers / lead-on guides
    for (const e of pm) { box('Zinc', steel, x, wy + .06, e * 1.2, .17, .06, .03); bar('Zinc', steel, V(x, wy + .06, e * 1.2), V(x, .06, e * 1.24), .07, .02, X); }
  }
  box('Weathered', grey, -.03, wy + .15, 0, .24, .22, 1.62, .03); box('Enamel', warm, -.03, wy + .285, 0, .2, .06, 1.2, .02);
  turn('Steel', steel, V(-.2, .2, 0), X, [[0, 0], [0, .075], [.5, .075], [.5, .05], [.53, .05], [.53, 0]], 14);
  for (const e of pm) {                                                             // detachable grips
    const z = e * .36;
    box('Zinc', 0x8b9092, -.05, -.02, z, .12, .22, .16, .015); box('Zinc', 0x8b9092, -.062, ROPE.haul + .02, z, .05, .2, .2, .012); box('Zinc', 0x8b9092, .062, ROPE.haul + .045, z, .05, .15, .2, .012);
    box('Zinc', 0x8b9092, 0, ROPE.haul + .1, z, .16, .06, .2, .012);
    tube('Trim', warm, Array.from({ length: 18 }, (_, i) => V(-.14 + .034 * Math.cos(i * 1.4), -.13 + i * .0115, z + .034 * Math.sin(i * 1.4))), .009, 4, false);
    bar('Zinc', steel, V(-.1, .09, z), V(-.31, .06, z + e * .1), .05, .025); turn('Rubber', black, V(-.33, .03, z + e * .1), X, [[0, 0], [0, .05], [.04, .05], [.04, 0]], 10);
  }
  group.userData = { trackRopeX: ROPE.half, trackRopeRadius: ROPE.r, haulRopeY: ROPE.haul };
  return B.finish(group);
}

// ---------------------------------------------------------------- tower
export function buildTower(h) {
  const group = new THREE.Group(), B = builder(finishes());
  group.name = 'Tower';
  const { box, bar, tube, turn, at, grid, prism } = B;
  const topY = h + 1.25, wt = 1.1, wb = wt + .085 * h, base = .55, half = y => mix(wb, wt, clamp((y - base) / (topY - base)));
  const leg = (sx, sz, y) => V(sx * half(y), y, sz * half(y));
  // Panel levels shrink with the width of the shaft.
  const levels = [base + .35]; let y = levels[0];
  while (y < topY - 1.2) { y += Math.max(2.4, 2.45 * half(y)); levels.push(y); }
  const k = (topY - .1 - levels[0]) / (levels.at(-1) - levels[0]); for (let i = 1; i < levels.length; i++) levels[i] = levels[0] + (levels[i] - levels[0]) * k;
  const rl = .13 + h * .0024, rb = .045 + h * .0007;
  const corners = [[1, 1], [1, -1], [-1, -1], [-1, 1]];
  for (const [sx, sz] of corners) {
    // Footing, base plate and holding-down bolts.
    const f = V(sx * wb, 0, sz * wb), c = .72 + h * .009;
    box('Concrete', 0xbfc0ba, f.x, -2.55, f.z, 2 * c + .9, .9, 2 * c + .9); box('Concrete', 0xbfc0ba, f.x, -.95, f.z, 2 * c, 2.7, 2 * c, .05);
    box('Weathered', grey, f.x, .44, f.z, .95, .05, .95); box('Concrete', 0xcbccc6, f.x, .408, f.z, 1.1, .03, 1.1);
    for (const [i, j] of corners) { box('Zinc', steel, f.x + i * .37, .5, f.z + j * .37, .05, .08, .05); }
    for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2, d = V(Math.cos(a), 0, Math.sin(a)); B.plate('Weathered', grey, f.clone().addScaledVector(d, .24).setY(.46), f.clone().addScaledVector(d, .24).setY(.8), .4, V(-d.z, 0, d.x)); }
    tube('Weathered', grey, [leg(sx, sz, .46), leg(sx, sz, h * .5), leg(sx, sz, topY)], [rl * 1.12, rl, rl * .88], 8, false);
    for (let i = 1; i < levels.length - 1; i += 3) { const p = leg(sx, sz, levels[i] + .5), d = leg(sx, sz, levels[i] + 1).sub(p).normalize(), r = rl; turn('Weathered', grey, p, d, [[-.045, r * .9], [-.045, r * 1.55], [.045, r * 1.55], [.045, r * .9]], 8); }
  }
  for (let f = 0; f < 4; f++) {
    const [a, b] = [corners[f], corners[(f + 1) % 4]], out = V(a[0] + b[0], 0, a[1] + b[1]).normalize();
    levels.forEach((y, i) => {
      if (i) bar('Weathered', grey, leg(...a, y), leg(...b, y), rb * 1.7, rb * 1.7, Y, false);
      // gussets, in the plane of the face
      for (const [p, q] of [[a, b], [b, a]]) { const g = leg(...p, y), d = leg(...q, y).sub(g).normalize(), s = .3 + half(y) * .05; B.plate('Weathered', 0xacb2b3, g.clone().addScaledVector(d, rl * .7).addScaledVector(out, -.02), g.clone().addScaledVector(d, rl * .7 + s).addScaledVector(out, -.02), s * 1.25, out); }
      if (i === levels.length - 1) return;
      const y1 = levels[i + 1], p = [leg(...a, y), leg(...b, y1), leg(...b, y), leg(...a, y1)], o = out.clone().multiplyScalar(rb * 1.1);
      bar('Weathered', grey, p[0].clone().add(o), p[1].clone().add(o), rb * 1.5, rb * 1.5, out, false); bar('Weathered', grey, p[2].clone().sub(o), p[3].clone().sub(o), rb * 1.5, rb * 1.5, out, false);
      const w0 = half(y), w1 = half(y1), t = w0 / (w0 + w1), c = V(0, mix(y, y1, t), 0).addScaledVector(out, mix(w0, w1, t));
      B.plate('Weathered', 0xacb2b3, c.clone().addScaledVector(Y, -.16), c.clone().addScaledVector(Y, .16), .32, out, rb * 1.2);
      if (w0 > 3.2) {                                                            // secondary struts in the wide panels
        const m = mix(y, y1, t); for (const s of [a, b]) bar('Weathered', grey, leg(...s, m), c, rb, rb, Y, false);
      }
    });
  }
  for (let i = 1; i < levels.length; i += 3) { const y = levels[i]; bar('Weathered', grey, leg(1, 1, y), leg(-1, -1, y), rb * 1.3, rb * 1.3, Y, false); bar('Weathered', grey, leg(1, -1, y), leg(-1, 1, y), rb * 1.3, rb * 1.3, Y, false); }

  // Ladder up the -z face, with fall-arrest cage; parallel to the leaning face.
  {
    const lp = (x, y, o) => V(x, y, -half(y) - .3 - o), y0 = .6, y1 = h - .1;
    for (const s of pm) bar('Zinc', steel, lp(s * .22, y0, 0), lp(s * .22, y1 + 1.1, 0), .05, .02, Z);
    const n = Math.floor((y1 - y0) / .47); for (let i = 1; i < n; i++) tube('Zinc', steel, [lp(-.22, y0 + i * .47, 0), lp(.22, y0 + i * .47, 0)], .018, 3, false);
    const m = Math.max(4, Math.round((y1 - 3) / 2.7)), hoop = [[-.22, 0], [-.36, .28], [-.2, .66], [.2, .66], [.36, .28], [.22, 0]];
    for (let i = 0; i <= m; i++) { const y = mix(2.8, y1, i / m); for (let j = 1; j < 6; j++) { const p = lp(hoop[j - 1][0], y, hoop[j - 1][1]), q = lp(hoop[j][0], y, hoop[j][1]); B.quad('Zinc', steel, p, q, q.clone().setY(y + .05), p.clone().setY(y + .05)); B.quad('Zinc', steel, q, p, p.clone().setY(y + .05), q.clone().setY(y + .05)); } }
    for (let j = 1; j < 5; j++) bar('Zinc', steel, lp(hoop[j][0], 2.8, hoop[j][1] - .012), lp(hoop[j][0], y1 + .05, hoop[j][1] - .012), .04, .012, V(hoop[j][0], 0, .3 - hoop[j][1]), false);
    levels.forEach((y, i) => { if (i && y < h - .5) for (const s of pm) bar('Zinc', steel, lp(s * .22, y, 0), V(s * .22, y, -half(y)), .04, .04, Y, false); });
  }

  // Head: service deck, twin cross-arm girders, portal frames, saddles, sheave trains.
  const deckY = h - .75, dw = 2.35, dd = 2.1, arm = topY + .02;
  function rail(pts, y) {
    for (const o of [.55, 1.05]) for (let i = 1; i < pts.length; i++) bar('Zinc', steel, V(pts[i - 1][0], y + o, pts[i - 1][1]), V(pts[i][0], y + o, pts[i][1]), .04, .04, Y, false);
    for (let i = 1; i < pts.length; i++) { const L = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]), n = Math.max(1, Math.round(L / 2.2)); for (let q = 0; q < n; q++) { const x = mix(pts[i - 1][0], pts[i][0], q / n), z = mix(pts[i - 1][1], pts[i][1], q / n); bar('Zinc', steel, V(x, y, z), V(x, y + 1.06, z), .04, .04, Z, false); } bar('Zinc', steel, V(pts[i - 1][0], y + .07, pts[i - 1][1]), V(pts[i][0], y + .07, pts[i][1]), .012, .13, Y, false); }
  }
  const it = half(deckY) + .12;
  for (const s of pm) { box('Zinc', 0x8d9193, 0, deckY, s * (it + dd) / 2, 2 * dw, .05, dd - it); box('Zinc', 0x8d9193, s * (it + dw) / 2, deckY, 0, dw - it, .05, 2 * it); for (const e of pm) { bar('Weathered', grey, leg(s, e, deckY - .1), V(s * dw, deckY - .09, e * half(deckY)), .1, .12, Y); bar('Weathered', grey, leg(s, e, deckY - 1.1), V(s * (dw - .15), deckY - .15, e * half(deckY)), .06, .06, Y, false); } }
  rail([[-.5, -dd], [-dw, -dd], [-dw, dd], [dw, dd], [dw, -dd], [.5, -dd]], deckY + .025);
  for (const e of pm) {                                                       // tapering box girders
    const z = e * wt, o = [[-6.15, .3], [-1.4, 0], [1.4, 0], [6.15, .3], [6.15, .72], [-6.15, .72]];
    prism('Weathered', grey, V(0, arm, z - .16), V(0, arm, z + .16), o, Y);
    box('Weathered', grey, 0, arm + .735, z, 12.36, .03, .44); for (const s of pm) { bar('Weathered', grey, V(s * 1.4, arm - .015, z), V(s * 6.15, arm + .285, z), .44, .03, Y); for (const x of [1.1, 2.6, 4.1, 5.6]) for (const q of pm) B.plate('Weathered', 0xacb2b3, V(s * x, arm + (x > 1.4 ? .3 * (x - 1.4) / 4.75 : 0), z + q * .19), V(s * x, arm + .72, z + q * .19), .07, X); }
  }
  for (const x of [-6, -4.3, -2.6, -.9, .9, 2.6, 4.3, 6]) bar('Weathered', grey, V(x, arm + .55, -wt + .16), V(x, arm + .55, wt - .16), .12, .2, Y, false);
  box('Zinc', 0x8d9193, 0, arm + .775, 0, 12.2, .04, .8);
  rail([[-6.05, -.55], [6.05, -.55], [6.05, .55], [-6.05, .55], [-6.05, -.55]], arm + .79);
  for (const s of pm) {                                                       // lifting gallows over each rope pair
    for (const e of pm) bar('Weathered', grey, V(s * 5, arm + .7, e * wt), V(s * 5, arm + 2.75, e * wt * .35), .11, .11, X);
    bar('Weathered', grey, V(s * 5, arm + 2.75, -1.5), V(s * 5, arm + 2.75, 1.5), .12, .16, Y); for (const e of pm) box('Trim', 0x7a7f80, s * 5, arm + 2.6, e * .95, .12, .16, .16, .02);
  }
  const sag = z => -z * z / 85, SL = 3.1;                                       // 42 m saddle radius
  for (const s of pm) at(s > 0 ? move(5, 0, 0) : move(-5, 0, 0).multiply(flipX), () => {
    for (const q of pm) {
      const x = q * ROPE.half, ox = q * .7;
      for (const e of pm) {                                                    // C-shaped hangers outside the carriage envelope
        bar('Weathered', grey, V(ox, arm + .2, e * wt), V(ox, h - .3, e * wt), .12, .26, Z, false); bar('Weathered', grey, V(ox + q * .06, h - .3, e * wt), V(x - q * .03, h - .3, e * wt), .22, .16, Y);
        bar('Weathered', 0xacb2b3, V(ox, h + .02, e * wt), V(x + q * .06, h - .2, e * wt), .02, .16, Y);
        bar('Weathered', grey, V(ox, arm + .3, e * .06), V(ox, h + .12, e * (wt - .08)), .07, .07, X, false);
      }
      const n = 6, row = (dx, dy) => Array.from({ length: n + 1 }, (_, i) => { const z = mix(-SL, SL, i / n), t = Math.abs(z) / SL; return V(x + dx, h + sag(z) + (dy < -.1 ? mix(dy, -.13, t ** 3) : dy), z); });
      // Beam with a grooved shoe; rope sits proud of the lips.
      const outl = [[-.06, -.034], [-.06, -.34], [.06, -.34], [.06, -.034], [.045, -.012], [.026, -.024], [-.026, -.024], [-.045, -.012]].map(p => row(...p));
      const rows = [...outl, outl[0]].map(r => r); for (let i = 1; i < rows.length; i++) grid(i > 3 && i < 8 ? 'Steel' : 'Weathered', i > 3 && i < 8 ? 0x8f9496 : grey, [rows[i - 1], rows[i]], { flat: true, flip: true });
      for (const i of [0, n]) { const f = outl.map(r => r[i]); for (let j = 2; j < f.length; j++) B.facing('Weathered', grey, [f[0], f[j - 1], f[j]], V(0, 0, i ? 1 : -1)); }
    }
    // Haul-rope sheave train carried from the tower side, clear of the hanger on the outside.
    for (const z of [-1.35, -.45, .45, 1.35]) {
      const r = .17, yy = h + ROPE.haul - .015 - r + .014 + sag(z);
      turn('Rubber', 0x25282a, V(-.05, yy, z), X, [[0, 0], [0, r + .02, steel, 'Zinc'], [.03, r - .012], [.07, r - .012], [.1, r + .02], [.1, 0, steel, 'Zinc']], 9);
      bar('Zinc', steel, V(-.13, yy, z), V(.075, yy, z), .05, .05, Y);
    }
    for (const e of pm) { bar('Weathered', grey, V(-.13, h - .5 + sag(.45), e * .3), V(-.13, h - .5 + sag(1.35), e * 1.5), .04, .16, Y); }
    bar('Weathered', grey, V(-.17, h - .56, -.95), V(-.17, h - .56, .95), .05, .16, Y);
    for (const e of pm) bar('Weathered', grey, V(-.7, h - .33, e * .9), V(-.15, h - .56, e * .9), .1, .1, Y);
    bar('Weathered', grey, V(-.7, h - .32, -1.2), V(-.7, h - .32, 1.2), .1, .12, Y);
  });
  group.userData = { ropeLevel: h, trackGauge: 10, trackRopeX: ROPE.half, haulRopeY: h + ROPE.haul };
  return B.finish(group);
}

// ---------------------------------------------------------------- station
export function buildStation() {
  const group = new THREE.Group(), B = builder(finishes());
  group.name = 'Station';
  const { box, bar, tube, turn, at, grid, patch, prism } = B;
  const WX = 11, WZ = 15.6, F = 2.9, LANE = 2.2, anth = 0x4b5154, light = 0xd9dad5, conc = 0xbdbeb8;
  const roofY = x => 11.92 - 1.75 * (Math.abs(x + 2.5) / 14.5) ** 2, soff = x => roofY(x) - .42;           // asymmetric shallow vault
  const wall = (z0, s) => (u, v, d) => s === 'x+' ? V(z0 + d, v, -u) : s === 'x-' ? V(z0 - d, v, u) : s === 'z+' ? V(u, v, z0 + d) : V(-u, v, z0 - d);
  // --- base: concrete ground floor going 1.5 m below grade
  const E = wall(WX, 'x+'), W = wall(-WX, 'x-');
  patch('Concrete', conc, W, -WZ, WZ, -1.5, F, 0, 1, 1); patch('Concrete', conc, E, -WZ, WZ, -1.5, .12, 0, 1, 1);
  for (const s of pm) {
    const S = wall(s * WZ, s > 0 ? 'z+' : 'z-');
    for (const [a, b, t] of [[-WX, -6.7, F], [-6.7, -3.3, LANE], [-3.3, 3.3, F], [3.3, 6.7, LANE], [6.7, WX, F]]) patch('Concrete', conc, S, s > 0 ? a : -b, s > 0 ? b : -a, -1.5, t, 0, 1, 1);
    // plant-room doors and louvres
    for (const [x, w, h, lou] of [[0, 1.9, 2.15, 0], [-8.8, 2.4, 1.1, 1], [8.8, 2.4, 1.1, 1]]) {
      const y = lou ? 1.45 : 1.12; box('Trim', anth, x, y, s * (WZ + .03), w + .14, h + .12, .12);
      if (lou) for (let i = 0; i < 8; i++) bar('Trim', 0x6b7174, V(x - w / 2, y - h / 2 + .1 + i * .125, s * (WZ + .11)), V(x + w / 2, y - h / 2 + .1 + i * .125, s * (WZ + .11)), .02, .1, V(0, .8, s * .6), false);
      else { for (const q of pm) box('Trim', 0x6b7174, x + q * w / 4, y, s * (WZ + .1), w / 2 - .03, h, .05); box('Steel', steel, x + .1, y - .05, s * (WZ + .15), .03, .3, .04); }
    }
  }
  // --- floors: raised platforms either side of the two cabin lanes
  for (const [a, b] of [[-WX, -6.7], [-3.3, 3.3], [6.7, WX]]) box('Grit', 0xa9a59b, (a + b) / 2, F - .15, 0, b - a - .02, .3, 2 * WZ - .06);
  for (const s of pm) {
    box('Grit', 0x85837d, s * 5, LANE - .1, 0, 3.4, .2, 2 * WZ - .06);
    for (const e of pm) {
      patch('Concrete', conc, wall(s * 5 + e * 1.7, e > 0 ? 'x-' : 'x+'), -WZ + .05, WZ - .05, LANE, F - .001, 0, 1, 1);
      box('Trim', amber, s * 5 + e * 1.82, F + .01, 0, .1, .07, 2 * WZ - 6);                          // platform edge line
      bar('Zinc', steel, V(s * 5 + e * 1.28, LANE + .35, -WZ - 1.5), V(s * 5 + e * 1.28, LANE + .35, WZ + 1.5), .08, .16, Y);         // cabin guide rails
      for (let i = 0; i < 6; i++) bar('Zinc', steel, V(s * 5 + e * 1.28, LANE, (i - 2.5) * 5.6), V(s * 5 + e * 1.28, LANE + .3, (i - 2.5) * 5.6), .08, .08, Z, false);
    }
    // cantilevered safety deck under each opening
    for (const e of pm) {
      const z0 = e * WZ, z1 = e * (WZ + 2.2); box('Zinc', 0x8d9193, s * 5, LANE - .03, (z0 + z1) / 2, 3.6, .06, 2.14);
      for (const x of [-1.7, 0, 1.7]) { bar('Weathered', anth, V(s * 5 + x, LANE - .16, z0), V(s * 5 + x, LANE - .16, z1), .1, .18, Y); bar('Weathered', anth, V(s * 5 + x, LANE - 1.2, z0), V(s * 5 + x, LANE - .22, z1 - e * .3), .08, .08, Y, false); }
      for (const x of [-1.85, 1.85]) for (const y of [.5, 1.0]) bar('Zinc', steel, V(s * 5 + x, LANE + y, z0), V(s * 5 + x, LANE + y, z1), .04, .04, Y, false);
      for (const x of [-1.85, 1.85]) for (const z of [.7, 1.45, 2.18]) bar('Zinc', steel, V(s * 5 + x, LANE - .1, e * (WZ + z)), V(s * 5 + x, LANE + 1.02, e * (WZ + z)), .04, .04, Z, false);
    }
  }
  // glass balustrades closing the platform ends between and beside the lanes
  for (const e of pm) for (const [a, b] of [[-6.6, -6.75], [-3.2, 3.2], [6.75, 6.6]]) if (b > a) {
    patch('Glass', 0x9fb1b5, wall(e * (WZ - .3), e > 0 ? 'z+' : 'z-'), a, b, F + .05, F + 1.05, 0, 1, 1); bar('Steel', steel, V(a, F + 1.08, e * (WZ - .3)), V(b, F + 1.08, e * (WZ - .3)), .05, .05, Y);
    for (let i = 0; i <= 4; i++) box('Steel', steel, mix(a + .05, b - .05, i / 4), F + .54, e * (WZ - .36), .05, 1.08, .05);
  }

  // --- glazed ground-floor concourse, set back behind the columns
  const G = wall(WX - 1.7, 'x+'), slab = 2 * WZ;
  box('Grit', 0xa8a59c, WX - .9, .02, 0, 1.9, .24, slab - .04); box('Timber', 0xd9b98c, WX - .85, F - .33, 0, 1.7, .06, slab - .5); box('Trim', light, WX - .02, F - .12, 0, .16, .72, slab + .1, .02);
  for (let i = 0; i < 12; i++) {
    const u0 = -WZ + i * slab / 12, u1 = u0 + slab / 12, core = i < 2 || i > 9;
    if (core) patch('Timber', 0xd9b98c, G, u0, u1, .12, F - .3, 0, 1, 1);
    else {
      const door = i === 5 || i === 6; pane(G, u0 + .04, u1 - .04, .2, F - .36, 0, i);
      bar('Trim', anth, G(u0, .13, .02), G(u0, F - .33, .02), .07, .14, X); if (i === 9) bar('Trim', anth, G(u1, .13, .02), G(u1, F - .33, .02), .07, .14, X);
      box('Trim', anth, WX - 1.68, .18, -(u0 + u1) / 2, .14, .12, 2.55); box('Trim', anth, WX - 1.68, 2.28, -(u0 + u1) / 2, .13, .07, 2.55);
      if (door) { bar('Trim', anth, G((u0 + u1) / 2, .2, .03), G((u0 + u1) / 2, 2.25, .03), .09, .13, X); for (const q of pm) bar('Steel', steel, G((u0 + u1) / 2 + q * .13, .85, .11), G((u0 + u1) / 2 + q * .13, 1.45, .11), .03, .03, X); }
    }
  }
  for (let i = 0; i <= 6; i++) { const z = mix(-WZ + .3, WZ - .3, i / 6); turn('Concrete', conc, V(WX - .3, .1, z), Y, [[0, .24], [F - .5, .24]], 14); }
  // concourse interior
  patch('Trim', 0xcfc8b8, wall(WX - 7.2, 'x+'), -WZ + 5, WZ - 5, .1, F - .3, 0, 1, 1); box('Grit', 0xb0aa9c, WX - 4.5, .05, 0, 5.4, .1, 21); box('Timber', 0xd9b98c, WX - 6.2, .65, -4, .9, 1.1, 6, .02);
  for (let i = 0; i < 6; i++) box('Glow', 0xe8e2d4, WX - 4.2, F - .33, (i - 2.5) * 3.2, 2.4, .04, .14);
  // entrance canopy
  box('Trim', light, WX + 1.1, F - .2, 0, 2.3, .2, 8.4, .03); box('Timber', 0xd9b98c, WX + 1.05, F - .33, 0, 2.05, .05, 8.1);
  for (const s of pm) bar('Steel', steel, V(WX + 1.9, F - .1, s * 3.4), V(WX + .05, F + 1.5, s * 3.4), .04, .04, Y);

  // --- upper hall, front curtain wall
  function pane(S, u0, u1, v0, v1, d, seed) {                              // each pane set very slightly out of true, as real glazing is
    const tx = (hash(seed, 211) - .5) * .012, ty = (hash(seed, 223) - .5) * .012, N = [];
    const p = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]].map(q => S(...q, d)), n = p[1].clone().sub(p[0]).cross(p[3].clone().sub(p[0])).normalize(), U = p[1].clone().sub(p[0]).normalize();
    for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) N.push(n.clone().addScaledVector(U, tx + a * .004).addScaledVector(Y, ty + b * .003).normalize());
    B.quad('Glass', 0xa3b6ba, ...p, N);
  }
  function curtain(S, a, b, n, y0, y1, rows, out, tag) {
    const w = (b - a) / n, up = out;
    for (let i = 0; i <= n; i++) bar('Trim', anth, S(a + i * w, y0, .02), S(a + i * w, typeof y1 === 'function' ? y1(a + i * w) : y1, .02), .06, .2, up, false);
    for (let i = 0; i < n; i++) {
      const top = typeof y1 === 'function' ? Math.min(y1(a + i * w), y1(a + i * w + w)) : y1;
      const ys = [y0, ...rows, top];
      for (let j = 1; j < ys.length; j++) pane(S, a + i * w + .02, a + i * w + w - .02, ys[j - 1], ys[j], 0, tag + i * 7 + j);
      if (typeof y1 === 'function') bar('Trim', anth, S(a + i * w + .03, top - .035, .015), S(a + i * w + w - .03, top - .035, .015), .13, .07, Y, false);
    }
    for (const y of [y0 + .035, ...rows, ...(typeof y1 === 'function' ? [] : [y1 - .035])]) bar('Trim', anth, S(a, y, .015), S(b, y, .015), .13, .07, Y, false);
  }
  const eaveE = soff(WX);
  curtain(E, -WZ + .12, WZ - .12, 20, F + .3, eaveE - .02, [4.35, 7.0], X, 1000);
  box('Trim', light, WX - .02, F + .265, 0, .2, .07, slab + .1);
  // rear wall: folded sheet with a ribbon window
  const eaveW = soff(-WX);
  patch('Cladding', 0x6b7376, W, -WZ, WZ, F, 6.4, 0, 1, 1); patch('Cladding', 0x6b7376, W, -WZ, WZ, 7.9, eaveW + .1, 0, 1, 1);
  patch('Cladding', 0x6b7376, W, -WZ, -9.6, 6.4, 7.9); patch('Cladding', 0x6b7376, W, 9.6, WZ, 6.4, 7.9);
  curtain(wall(-WX + .08, 'x-'), -9.6, 9.6, 12, 6.4, 7.9, [], X.clone().negate(), 2000); box('Trim', anth, -WX - .05, 6.38, 0, .22, .06, 19.4); box('Trim', anth, -WX - .05, 7.93, 0, .22, .06, 19.4);
  box('Trim', anth, -WX - .03, F + .02, 0, .12, .1, slab + .1);
  for (const [z, w, h] of [[-10, 3.2, 2.5], [-3, 1.1, 2.1], [6, 1.1, 2.1]]) { box('Trim', anth, -WX - .02, h / 2 + .05, z, .14, h + .1, w + .16); if (w > 2) for (let i = 0; i < 9; i++) box('Trim', 0x7d8487, -WX - .09, .22 + i * .27, z, .06, .25, w); else box('Trim', 0x7d8487, -WX - .09, h / 2, z, .06, h - .06, w); }
  for (const z of [-14.6, -5.2, 5.2, 14.6]) { tube('Zinc', steel, [V(-WX - .55, eaveW + .12, z), V(-WX - .16, eaveW - .35, z), V(-WX - .16, -.2, z)], .055, 6, false); for (const y of [1, 4.6, 8.2]) box('Zinc', steel, -WX - .1, y, z, .2, .04, .15); }
  patch('Cladding', 0xb9bdbb, wall(-WX + .2, 'x+'), -WZ + .1, WZ - .1, F, 6.4); patch('Cladding', 0xb9bdbb, wall(-WX + .2, 'x+'), -WZ + .1, WZ - .1, 7.9, eaveW);

  // --- open ends: portal frame, sheet header, glazed return beside the front
  for (const s of pm) {
    const S = wall(s * WZ, s > 0 ? 'z+' : 'z-'), hd = 9.85, u = x => s * x;
    const top = (a, b, y, k, c, d, flip) => { const n = 10, r0 = [], r1 = []; for (let i = 0; i <= n; i++) { const x = s > 0 !== !!flip ? mix(a, b, i / n) : mix(b, a, i / n); r0.push(V(x, y, s * (WZ + d))); r1.push(V(x, soff(x) + .05, s * (WZ + d))); } grid(k, c, [r0, r1], { flat: true }); };
    top(-7.4, 7.4, hd, 'Cladding', 0x6b7376, 0); top(-7.4, 7.4, hd, 'Cladding', 0xb9bdbb, -.3, true);
    top(-WX, -7.4, F, 'Cladding', 0x6b7376, 0); top(-WX, -7.4, F, 'Cladding', 0xb9bdbb, -.3, true);
    const a = s > 0 ? 7.4 : -WX + .1, b = s > 0 ? WX - .1 : -7.4; curtain(S, a, b, 2, F + .3, q => soff(s * q) - .02, [4.35, 7.0], V(0, 0, s), 3000 + s * 50); box('Trim', light, 9.2, F + .1, s * (WZ - .02), 3.7, .4, .2, .02);
    for (const e of pm) bar('Trim', light, V(e * 7.4, F - .4, s * (WZ - .1)), V(e * 7.4, hd + .3, s * (WZ - .1)), .5, .62, X); bar('Trim', light, V(-7.65, hd + .1, s * (WZ - .1)), V(7.65, hd + .1, s * (WZ - .1)), .62, .5, Y);
    bar('Trim', 0x8b9092, V(0, F, s * (WZ - .4)), V(0, hd, s * (WZ - .4)), .3, .3, X);
    box('Trim', anth, WX - .03, (F + eaveE) / 2 + .1, s * (WZ - .05), .26, eaveE - F, .26, .02);
    // rope entry saddles under the header
    for (const q of pm) for (const r of pm) { const x = q * 5 + r * ROPE.half; prism('Weathered', grey, V(x - .05, 8.47, s * (WZ - 1.4)), V(x + .05, 8.47, s * (WZ - 1.4)), [[-1.5, -.12], [-1.2, -.3], [1.2, -.3], [1.5, -.12], [1.5, -.03], [.8, 0], [-.8, 0], [-1.5, -.03]], Y); bar('Weathered', grey, V(x + r * .22, 8.25, s * (WZ - 1.4)), V(x + r * .22, hd + .2, s * (WZ - 1.4)), .1, .22, Z, false); B.plate('Weathered', grey, V(x - r * .02, 8.28, s * (WZ - 1.4)), V(x + r * .27, 8.28, s * (WZ - 1.4)), .2, Y, .12); }
    for (const q of pm) bar('Weathered', anth, V(q * 5 - 1.2, hd + .1, s * (WZ - 1.4)), V(q * 5 + 1.2, hd + .1, s * (WZ - 1.4)), .3, .3, Y);
  }

  // --- roof
  const RZ = 17, xs = Array.from({ length: 21 }, (_, i) => mix(-12.2, 12.2, i / 20)), run = [0]; for (let i = 1; i < 21; i++) run.push(run[i - 1] + Math.hypot(xs[i] - xs[i - 1], roofY(xs[i]) - roofY(xs[i - 1])));
  const curve = (z, f) => xs.map(x => V(x, f(x), z));
  grid('Seamed', 0xb4babb, [curve(RZ, roofY), curve(-RZ, roofY)], { uv: (i, j) => [i * 2 * RZ, run[j]] });
  grid('Timber', 0xd9b98c, [curve(-RZ, soff), curve(RZ, soff)], { uv: (i, j) => [i * 2 * RZ, run[j]] });
  for (const s of pm) {
    const f = curve(s * RZ, soff), t = curve(s * RZ, roofY), r = [f, t]; if (s < 0) r.forEach(q => q.reverse()); grid('Trim', light, r, { flat: true });
    const cap = xs.filter((_, i) => i % 2 === 0).map(x => V(x, roofY(x) + .025, s * (RZ - .06))); for (let i = 1; i < 11; i++) bar('Trim', light, cap[i - 1], cap[i], .16, .09, Y, i === 1 || i === 10);
    const x = s * 12.2; box('Trim', light, x, (roofY(x) + soff(x)) / 2, 0, .06, .46, 2 * RZ);
    prism('Trim', 0x8b9092, V(x, roofY(x) - .12, -RZ), V(x, roofY(x) - .12, RZ), [[.03, -.12], [.17, -.12], [.2, .05], [.17, .05], [.15, -.09], [.03, -.09]].map(([a, b]) => [s * a, b])[s > 0 ? 'slice' : 'reverse'](), Y);
    for (const q of [9.6, 11.1]) { const xx = s * q; for (const o of [.09, .2]) bar('Zinc', steel, V(xx, roofY(xx) + o, -RZ + .3), V(xx, roofY(xx) + o, RZ - .3), .035, .035, Y); for (let i = 0; i < 11; i++) bar('Zinc', steel, V(xx, roofY(xx) - .02, (i - 5) * 3.3), V(xx, roofY(xx) + .23, (i - 5) * 3.3), .04, .05, Z, false); }       // snow guards
  }
  for (const z of [-9, -1.5, 7]) {                                          // smoke vents / rooflights and exhausts
    const x = -6.2; box('Trim', 0x8b9092, x, roofY(x) + .1, z, 1.6, .36, 2.4); box('Frit', 0x59666b, x, roofY(x) + .3, z, 1.4, .06, 2.2);
  }
  for (const [x, z] of [[-8.6, 11], [-8.6, 12.4]]) turn('Zinc', steel, V(x, roofY(x) - .1, z), Y, [[0, .22], [.55, .22], [.55, .36], [.62, .36], [.78, 0]], 10);

  // --- structure and machinery seen through the openings
  for (let i = 0; i < 7; i++) {
    const z = (i - 3) * 4.7; for (let j = 0; j < 6; j++) { const a = mix(-WX + .3, WX - .3, j / 6), b = mix(-WX + .3, WX - .3, (j + 1) / 6); bar('Trim', light, V(a, soff(a) - .24, z), V(b, soff(b) - .24, z), .22, .46, Y, false); }
    for (const x of [-WX + .45, WX - .45]) bar('Trim', light, V(x, F, z), V(x, soff(x) - .2, z), .22, .34, X, false);
  }
  for (const s of pm) {
    for (const e of pm) bar('Weathered', grey, V(s * 5 + e * .4, 8.42, -WZ + 2.9), V(s * 5 + e * .4, 8.42, WZ - 2.9), .1, .1, Y); bar('Weathered', grey, V(s * 5 - s * .95, 9.05, -WZ + 1), V(s * 5 - s * .95, 9.05, WZ - 1), .16, .34, Y);
    for (let i = 0; i < 10; i++) turn('Rubber', black, V(s * 5 - s * .72 - .06, 9.02, (i - 4.5) * 2.6), X, [[0, .1], [0, .24], [.12, .24], [.12, .1]], 8);
    for (let i = 0; i < 7; i++) { const z = (i - 3) * 4.7; for (const e of pm) bar('Weathered', grey, V(s * 5 + e * .72, 8.4, z), V(s * 5 + e * .72, soff(s * 5 + e * .72) - .4, z), .1, .14, Z, false); for (const e of pm) bar('Weathered', grey, V(s * 5 + e * .72, 8.38, z), V(s * 5 + e * .4, 8.38, z), .12, .1, Y, false); }
    for (let i = 0; i < 6; i++) B.plate('Glow', 0xe8e2d4, V(s * 2.4, 9.9, (i - 2.5) * 4.7 - 1.3), V(s * 2.4, 9.9, (i - 2.5) * 4.7 + 1.3), .16, Y, .05);
  }
  turn('Weathered', 0x7f8a86, V(0, 8.05, 5), Y, [[.05, .4], [.05, 1.9], [-.1, 1.95], [-.1, 2.1], [.04, 2.02], [.16, 2.02], [.3, 2.1], [.15, 1.9], [.15, .4]], 22);
  box('Weathered', 0x7f8a86, 0, 9.0, 5, 1.1, .8, 1.5); tube('Weathered', 0x55706a, [V(0, 9.0, 3), V(0, 9.0, 4.3)], .42, 14); bar('Weathered', grey, V(0, F, 5), V(0, 8, 5), .8, .8, X);
  box('Glass', 0xa3b6ba, 0, 4.4, -6, 2.6, 1.3, 3.4); box('Trim', light, 0, 3.32, -6, 2.8, .84, 3.6); box('Trim', light, 0, 5.14, -6, 3.0, .18, 3.8); box('Trim', anth, 0, 3.95, -5.2, 1.6, .5, .5);
  group.userData = { ropeLevel: 8.5, trackGauge: 10, platformLevel: F, cabinLaneX: 5 };
  return B.finish(group);
}

// ---------------------------------------------------------------- rope
export function buildRope(points, r) {
  const p = points.map(q => V(...q)).filter((q, i, a) => !i || q.distanceTo(a[i - 1]) > 1e-6), n = 8, rope = 2 * Math.PI * r;
  if (p.length < 2) throw new RangeError('buildRope needs two distinct points');
  const pos = [], nor = [], uv = [], idx = []; let x, y, run = 0;
  p.forEach((q, i) => {
    const d = (p[i + 1] || q).clone().sub(p[i - 1] || q).normalize();
    if (!x) { x = (Math.abs(d.y) < .97 ? Y : Z).clone().cross(d).normalize(); y = d.clone().cross(x); } else { y = d.clone().cross(x).normalize(); x = y.clone().cross(d); }
    if (i) run += q.distanceTo(p[i - 1]);
    for (let j = 0; j <= n; j++) {
      const a = j % n * 2 * Math.PI / n, v = x.clone().multiplyScalar(Math.cos(a)).addScaledVector(y, Math.sin(a)), s = q.clone().addScaledVector(v, r);
      pos.push(s.x, s.y, s.z); nor.push(v.x, v.y, v.z); uv.push(j / n * rope, run);
      if (i && j < n) { const b = i * (n + 1) + j, c = b - n - 1; idx.push(c, c + 1, b + 1, c, b + 1, b); }
    }
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  g.computeBoundingSphere(); return g;
}
