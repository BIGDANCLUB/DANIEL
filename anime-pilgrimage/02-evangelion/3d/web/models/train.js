// Generic mountain railway car and catenary pole: buildCar, buildCatenaryPole. Metres, x east, y up, z south.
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
  // Gloss enamel; the 4 m tile height equals height above rail, so brake dust settles along the sills.
  const livery = surface('livery', 1024, 320, 14.7, 4, 158, (u, v, g) => {
    const y = 4 * v, mist = noise(u, v, 26, 7), streak = Math.pow(noise(u, v, 385, 8), 5) * (.04 + mist * mist), wash = noise(u, v, 83, 7) * noise(u, v, 9, 4);
    const near = Math.min(Math.abs((u * 2) % 1 - .5) * 7.35, 3) / 3, dust = clamp((1.62 - y) * 1.5) * clamp(y * 3) * (.34 + .3 * mist + .3 * (1 - near)) + .1 * step(3.0, 3.5, y) * mist;
    const val = 229 - 12 * streak - 4 * mist - 15 * wash + 3 * (g - .5);
    return [val - 23 * dust, val - 44 * dust, val - 60 * dust, .2 + .06 * streak + .1 * wash + .34 * dust, .0006 * mist + .00004 * g];
  });
  // Vermilion coat: the dust lightens the dark channels instead of tinting them, which keeps the red saturated.
  const redcoat = surface('redcoat', 1024, 320, 14.7, 4, 206, (u, v, g) => {
    const y = 4 * v, mist = noise(u, v, 26, 7), streak = Math.pow(noise(u, v, 385, 8), 5) * (.04 + mist * mist), wash = noise(u, v, 83, 7) * noise(u, v, 9, 4), fade = fbm(u, v, 7, 3, 14);
    const near = Math.min(Math.abs((u * 2) % 1 - .5) * 7.35, 3) / 3, dust = clamp((1.62 - y) * 1.5) * clamp(y * 3) * (.34 + .3 * mist + .3 * (1 - near));
    return [230 - 10 * streak - 11 * wash - 6 * fade - 22 * dust + 2 * (g - .5), 209 + 9 * wash + 20 * dust + 4 * fade, 208 + 6 * wash + 13 * dust + 3 * fade, .19 + .06 * streak + .1 * wash + .36 * dust, .0006 * mist + .00004 * g];
  });
  const roofing = surface('roofing', 768, 768, 5.3, 5.3, 110, (u, v, g) => {
    const st = fbm(u, v, 5, 5, 3), soot = step(.45, .8, fbm(u, v, 9, 3, 6)), f = noise(u, v, 380, 380, 8), run = noise(u, v, 150, 4, 9) ** 3;
    const val = 205 - 34 * st - 34 * soot - 20 * run + 13 * (g - .5);
    return [val, val - 4 - 9 * soot, val - 10 - 18 * soot, .74 + .16 * st, .0011 * f + .0004 * g];
  });
  const oxide = surface('oxide', 512, 512, 2.9, 2.9, 152, (u, v, g) => {
    const st = fbm(u, v, 6, 6, 21), fine = noise(u, v, 117, 9, 22), d = st ** 2 * 80 + 5 * fine, a = 214 - .3 * d + 12 * (g - .5);
    return [a, a - .22 * d, a - .45 * d, .66 + .3 * st, .0008 * g + .0012 * st];
  });
  const spun = surface('spun', 512, 1024, 1.1, 4, 120, (u, v, g) => {
    const cl = fbm(u, v, 3, 7, 31), run = noise(u, v, 50, 3, 33) ** 2, pit = noise(u, v, 90, 330, 34) > .93 ? 1 : 0, val = 200 - 32 * cl - 34 * run - 24 * pit + 8 * (g - .5);
    return [val, val - 2, val - 7, .8 + .12 * cl, .0006 * cl + .0003 * g - .001 * pit];
  });
  const zinc = surface('zinc', 512, 512, 1.6, 1.6, 120, (u, v, g) => { const st = fbm(u, v, 9, 7, 41), sp = noise(u, v, 60, 60, 44), val = 200 - 34 * st + 12 * (sp - .5) + 4 * (g - .5); return [val, val, val - 2, .42 + .3 * st, .0002 * st]; });
  const lamp = (rough, emissive, emissiveIntensity) => ({ rough, metal: .1, opt: { emissive, emissiveIntensity } });
  return {
    Livery: { rough: 1, metal: 0, maps: livery }, Red: { rough: 1, metal: 0, maps: redcoat }, Roof: { rough: 1, metal: 0, maps: roofing }, Chassis: { rough: 1, metal: .1, maps: oxide }, Spun: { rough: 1, metal: 0, maps: spun }, Zinc: { rough: 1, metal: .7, maps: zinc },
    Steel: { rough: .3, metal: .88 }, Tread: { rough: .24, metal: .95 }, Frit: { rough: .12, metal: 0 }, Rubber: { rough: .8, metal: 0 }, Trim: { rough: .45, metal: 0 }, Fabric: { rough: .9, metal: 0 }, Porcelain: { rough: .14, metal: 0 }, Copper: { rough: .5, metal: .85 },
    Glass: { rough: .04, metal: .85, opt: { opacity: .5, transparent: true, side: THREE.DoubleSide, depthWrite: false } },
    Saloon: lamp(.5, 0xfff2dc, 1.1), Head: lamp(.1, 0xffedca, 2.2), HeadOff: { rough: .08, metal: .75 }, Tail: lamp(.14, 0xe01c0c, 1.5), TailOff: { rough: .12, metal: .1 },
  };
}

const red = 0xae3403, cream = 0xf0e6cc, white = 0xf4f3ee, silver = 0xb9bdbd, black = 0x1a1d1f, under = 0x4a4e50, iron = 0x3b3f41, mid = 0x6b7174, steel = 0xaaaeae;
const turnY = new THREE.Matrix4().makeRotationY(Math.PI);

// ---------------------------------------------------------------- car
export function buildCar({ cab = 'none', pantograph = cab === 'front' || cab === 'both' } = {}) {
  if (!['front', 'rear', 'both', 'none'].includes(cab)) throw new RangeError("cab must be 'front', 'rear', 'both' or 'none'");
  const group = new THREE.Group(), B = builder(finishes());
  group.name = 'Mountain railcar ' + cab;
  const { bar, tube, turn, grid, patch, hole, strip, loop, at, prism } = B;
  const box = (k, c, x, y, z, w, h, d, e = 0) => B.box(k, c, x, y, z, w, h, d, w + h + d > 2.4 ? e : 0);        // bevel large cases only
  const W = 1.285, HL = 7.35, y0 = .92, sill = 1.84, head = 3.02, eave = 3.29, top = 3.39;
  const nose = { R: .42, bow: .24, L: HL - .24, rake: v => v > 1.7 ? .2 * ((v - 1.7) / 1.7) ** 1.25 : .07 * ((1.7 - v) / .8) ** 2 };
  const flat = { R: .13, bow: 0, L: HL, rake: () => 0 };
  const kinds = { front: ['head', 'gang'], rear: ['gang', 'tail'], both: ['head', 'tail'], none: ['gang', 'gang'] }[cab], shape = k => k === 'gang' ? flat : nose;
  const lean = v => v > 2.5 ? .05 * ((v - 2.5) / .9) ** 2 : 0;
  // End plan: one point of the bowed, round-cornered outline. t runs left to right seen from outside (+z end).
  function plan(E, u, is, ie, y, d = 0) {
    const R = E.R, a = Math.PI * R / 2, h = W - R; let x, z, nx, nz;
    if (u < a) { const t = u / R; nx = -Math.cos(t); nz = Math.sin(t); x = -h + R * nx; z = -R + R * nz; }
    else if (u < a + 2 * h) { nx = 0; nz = 1; x = -h + u - a; z = 0; }
    else { const t = (u - a - 2 * h) / R; nx = Math.sin(t); nz = Math.cos(t); x = h + R * nx; z = -R + R * nz; }
    x += nx * (d - is);
    return V(x, y, E.L + z + E.bow * (1 - (x / W) ** 2) + nz * (d - ie));
  }
  const side = (u, v, d) => V(W - lean(v) + d, v, -u);
  const zones = [[y0, 1.0, 'Trim', under], [1.0, sill - .05, 'Red', red], [sill - .05, sill, 'Livery', silver]], over = [[head, head + .045, 'Livery', silver], [head + .045, eave, 'Red', red], [eave, top, 'Livery', white]];
  const lining = 0xd2cbb9, skin = .07;

  // Window: aluminium surround standing 12 mm proud, gasket, deep-set tinted pane, optional top hopper.
  function window(S, rect, h, r, { m = 1, nc = 2, frame = silver, kind = 'Steel', hopper = true, paint = cream, pk = 'Livery', gm = 1 } = {}) {
    hole(pk, paint, S, rect, h, r, { m, nc });
    const a = loop(h, r, 0, nc, m), c = loop(h, r, .036, nc, m), e = loop(h, r, .05, nc, m);
    strip(kind, frame, S, a, 0, c, .012); strip('Rubber', black, S, c, .012, e, -.03);
    patch('Glass', 0x92a4a6, S, h[0] + .03, h[1] - .03, h[2] + .03, h[3] - .03, -.024, gm, 2);
    hole('Trim', lining, S, rect, h, r, { d: -skin, m, nc: 2, flip: true });
    if (hopper) { const y = h[3] - .3; patch(kind, frame, S, h[0] + .04, h[1] - .04, y - .02, y + .02, .008, m, 1); patch('Rubber', black, S, h[0] + .04, h[1] - .04, y - .032, y - .02, .004, m, 1); }
  }
  const skinPatch = (S, a, b, list, m = 1) => { for (const [v0, v1, k, c] of list) patch(k, c, S, a, b, v0, v1, 0, m, v1 > 2.5 && v1 - v0 > .1 ? 2 : 1); };

  function flank(left, right) {                                            // +x side; left is the +z end
    const zl = shape(left).L - shape(left).R, zr = shape(right).L - shape(right).R, dw = .66, dc = 4.42;
    for (const [a, b] of [[-zl, -dc - dw], [-dc + dw, dc - dw], [dc + dw, zr]]) { skinPatch(side, a, b, zones); skinPatch(side, a, b, over); patch('Trim', lining, side, a, b, y0 + .1, sill, -skin, 1, 1, true); patch('Trim', lining, side, a, b, head, top, -skin, 1, 1, true); }
    const n = 5, p = 2 * (dc - dw) / n;
    for (let i = 0; i < n; i++) { const a = -dc + dw + i * p; window(side, [a, a + p, sill, head], [a + .1, a + p - .1, sill + .1, head - .06], .09); }
    for (let i = 1; i < n; i++) { const u = -dc + dw + i * p; bar('Red', red, side(u, 1.02, .003), side(u, sill - .06, .003), .012, .014, X, false); }      // sheet joints
    [[left, -zl, -dc - dw, 1], [right, dc + dw, zr, -1]].forEach(([k, a, b, s]) => {
      if (k === 'gang') { const c = (a + b) / 2; window(side, [a, b, sill, head], [c - .68, c + .68, sill + .1, head - .06], .09); return; }
      // crew compartment: droplight, door joints, handrails
      const c = (a + b) / 2 + s * .06, w = [c - .36, c + .36, sill + .06, head - .06]; window(side, [a, b, sill, head], w, .08);
      for (const u of [c - .46, c + .46]) for (const [v0, v1, col] of [[1.04, sill - .05, red], [sill, head, cream]]) bar('Livery', col, side(u, v0, .004), side(u, v1, .004), .016, .02, X, false);
      for (const q of pm) tube('Steel', steel, [[1.25, 0], [1.29, .06], [2.35, .06], [2.39, 0]].map(([v, d]) => side(c + q * .53, v, d)), .014, 4, false);
      box('Steel', steel, W + .02, 1.62, -c - .3, .05, .035, .13);
      box('Chassis', iron, W - .08, .62, -c, .2, .04, .5); for (const q of pm) bar('Chassis', iron, V(W - .1, .6, -c + q * .22), V(W - .16, y0, -c + q * .22), .05, .02, X, false);
    });
    // Doorways: recessed pair of leaves in a stainless portal
    const leaf = (u, v, d) => side(u, v, d - .055);
    for (const o of [-dc, dc]) {
      skinPatch(side, o - dw, o + dw, [over[1], over[2]]); patch('Trim', lining, side, o - dw, o + dw, head, top, -skin, 1, 1, true);
      const O = [o - dw, o + dw, y0, head + .045], q0 = loop(O, .03, 0, 2), q1 = loop(O, .03, .03, 2); strip('Steel', silver, side, q0, .012, q1, -.06);
      for (const s of pm) {
        const a = s < 0 ? o - dw + .02 : o + .006, b = s < 0 ? o - .006 : o + dw - .02;
        patch('Red', red, leaf, a, b, y0 + .02, sill - .05, 0, 1, 1); patch('Livery', silver, leaf, a, b, sill - .05, sill, 0, 1, 1); patch('Trim', lining, leaf, a, b, y0 + .02, sill, -.045, 1, 1, true);
        const dg = side((a + b) / 2, 2.4, -.055);
        window(leaf, [a, b, sill, head + .03], [a + .08, b - .08, sill + .06, head - .06], .09, { hopper: false, frame: black, kind: 'Rubber' });
        box('Steel', steel, W - .05, 1.62, -(o + s * .09), .03, .2, .035);
      }
      patch('Rubber', black, leaf, o - .014, o + .014, y0 + .02, head + .03, .012, 1, 2);
      box('Steel', silver, W + .015, y0 + .0, -o, .13, .035, 2 * dw + .06); box('Livery', white, W - .02, head + .1, -o, .1, .035, 2 * dw + .16);           // tread, drip strip
      box('Chassis', iron, W - .12, .7, -o, .2, .05, 1.1); for (const q of pm) bar('Chassis', iron, V(W - .14, .68, -o + q * .45), V(W - .2, y0, -o + q * .45), .06, .02, X, false);
      box('TailOff', 0x9c2010, W - .01, head + .17, -o + .78, .05, .09, .07, .012);                // door-closing lamp
    }
    bar('Livery', white, side(-zl, top + .0, .015), side(zr, top + .0, .015), .05, .06, Y);        // rain gutter
    for (const z of [zl - .12, -zr + .12]) for (const [k, c, v0, v1] of [['Red', red, 1.02, sill - .05], ['Livery', cream, sill - .05, head + .045], ['Red', red, head + .045, eave], ['Livery', white, eave, top]]) tube(k, c, [side(-z, v1, .018), side(-z, v0, .018)], .016, 4, false);
  }
  flank(...kinds); at(turnY, () => flank(kinds[1], kinds[0]));

  // ---- ends, modelled at +z
  function nosing(lit) {
    const E = nose, a = Math.PI * E.R / 2, T = 2 * a + 2 * (W - E.R), c = T / 2, S = (u, v, d) => plan(E, u, lean(v), E.rake(v), v, d);
    for (const [v0, v1, k, col] of [...zones, ...over]) patch(k, col, S, 0, T, v0, v1, 0, 14, v1 - v0 > .3 ? 2 : 1);
    const m0 = 1.24;
    for (const s of pm) {
      const r = s < 0 ? [0, c - m0] : [c + m0, T]; patch('Livery', cream, S, ...r, sill, head, 0, 3, 4);
      const R = s < 0 ? [c - m0, c] : [c, c + m0], h = s < 0 ? [c - m0 + .07, c - .035] : [c + .035, c + m0 - .07];
      hole('Frit', black, S, [...R, sill, head], [h[0], h[1], sill + .09, head - .1], .11, { m: 6 });
      const l0 = loop([h[0], h[1], sill + .09, head - .1], .11, 0, 4, 6), l1 = loop([h[0], h[1], sill + .09, head - .1], .11, .02, 4, 6); strip('Rubber', black, S, l0, 0, l1, -.035);
      patch('Glass', 0x92a4a6, S, h[0], h[1], sill + .09, head - .1, -.02, 8, 4);
      hole('Trim', 0x4a4d4e, S, [...R, sill, head], [h[0], h[1], sill + .09, head - .1], .11, { d: -.08, m: 6, nc: 2, flip: true });
      patch('Trim', 0x4a4d4e, S, ...r, sill, head, -.08, 3, 2, true);
      // wiper
      const p = S(c + s * .3, sill - .02, .05), q = S(c + s * .62, sill + .52, .035); { const o = S(c + s * .3, sill - .02, .03); box('Rubber', black, o.x, o.y, o.z, .07, .06, .08); } bar('Rubber', black, p, q, .022, .016, Z, false); bar('Rubber', black, S(c + s * .6, sill + .2, .03), S(c + s * .64, sill + .84, .03), .02, .03, Z, false);
      // lamp cluster: headlamp and tail lamp behind one oval bezel
      const lu = c + s * .76, lv = 1.42, bz = [lu - .27, lu + .27, lv - .125, lv + .125], b0 = loop(bz, .12, 0, 3, 2), b1 = loop(bz, .12, .034, 3, 2);
      strip('Steel', silver, S, b0, .0, b1, .036); patch('Frit', black, S, bz[0] + .03, bz[1] - .03, bz[2] + .03, bz[3] - .03, .02, 4, 1);
      const lampAt = (u, r, kind, col) => { const o = S(u, lv, .015), n = B.normalOf(S, u, lv, 0); turn('Steel', silver, o, n, [[0, r + .018], [.036, r + .012], [.018, r * .92], [.034, 0, col, kind]], 12); };
      lampAt(lu + s * .1, .082, lit === 'head' ? 'Head' : 'HeadOff', lit === 'head' ? 0xf5ecd6 : 0xb9bcbb); lampAt(lu - s * .125, .058, lit === 'tail' ? 'Tail' : 'TailOff', 0xa81c10);
      tube('Steel', steel, [[1.62, 0], [1.6, .06], [1.18, .06], [1.16, 0]].map(([v, d]) => S(c + s * 1.17, v, d)), .014, 4, false);
      // buffer-beam steps, jumper hoses
      const hp = [[.62, .8, .02], [.62, .56, .16], [.7, .42, .15], [.8, .5, .05], [.82, .7, -.05]].map(([x, y, d]) => V(s * x, y, HL + d - .05)); tube('Rubber', black, new THREE.CatmullRomCurve3(hp).getPoints(5), .024, 4, false);
      box('Steel', steel, s * .5, 1.12, HL + .0, .42, .035, .17);
    }
    // blind panel (blank), roof-line headlamps
    { const u0 = c - .36, u1 = c + .36; patch('Frit', black, S, u0, u1, head + .055, eave - .02, .034, 4, 1); for (const [p, q, r, t] of [[u0 - .025, u1 + .025, head + .03, head + .055], [u0 - .025, u1 + .025, eave - .02, eave + .005], [u0 - .025, u0, head + .055, eave - .02], [u1, u1 + .025, head + .055, eave - .02]]) patch('Trim', silver, S, p, q, r, t, .045, 4, 1); }
    for (const s of pm) { const o = S(c + s * .62, 3.17, -.01); turn('Steel', silver, o, Z, [[0, .1], [.07, .092], [.04, .072], [.06, 0, lit === 'head' ? 0xf5ecd6 : 0xb9bcbb, lit === 'head' ? 'Head' : 'HeadOff']], 11); }
    // headstock, tight-lock coupler, plough
    const sk = (y, i, xw) => Array.from({ length: 7 }, (_, j) => { const x = mix(-xw, xw, j / 6); return V(x, y, HL - .07 - i - .3 * (x / 1.2) ** 2); });
    grid('Chassis', under, [sk(.6, .1, 1.1), sk(.94, .02, 1.16)], {}); grid('Chassis', under, [sk(.6, .16, 1.1), sk(.94, .08, 1.16)], { flip: true }); grid('Chassis', under, [sk(.2, .12, .98), sk(.47, .22, 1.02)], {}); grid('Chassis', under, [sk(.2, .17, .98), sk(.47, .27, 1.02)], { flip: true });
    for (const y of [.98, 1.05]) bar('Chassis', iron, V(-.62, y, HL + .0), V(.62, y, HL + .0), .1, .035, Y);
    for (const s of pm) bar('Chassis', iron, V(s * .7, .3, HL - .3), V(s * .7, .85, HL - .5), .1, .06, Z, false);
    box('Chassis', iron, 0, .66, HL - .12, .3, .22, .5, .02); box('Chassis', mid, 0, .66, HL + .2, .36, .28, .2, .03); box('Steel', steel, .07, .66, HL + .31, .14, .16, .06, .015); box('Rubber', black, -.09, .66, HL + .3, .1, .12, .02); box('Chassis', iron, 0, .47, HL + .1, .26, .1, .26, .015);
    // desk and partition
    box('Trim', 0x4d5254, 0, 1.45, HL - .78, 2.1, .7, .5, .03); box('Trim', 0x2f3335, -.5, 1.84, HL - .74, .8, .1, .34, .02); box('Fabric', 0x4a4038, -.5, 1.75, HL - 1.42, .46, .7, .1, .03);
    box('Trim', lining, 0, 1.5, 5.24, 2.36, 1.1, .05); for (const x of [-1.02, -.38, .38, 1.02]) box('Trim', lining, x, 2.62, 5.24, .3, 1.14, .05); box('Trim', lining, 0, 3.12, 5.24, 2.36, .24, .05);
  }
  function gangway() {
    const E = flat, a = Math.PI * E.R / 2, T = 2 * a + 2 * (W - E.R), c = T / 2, S = (u, v, d) => plan(E, u, lean(v), 0, v, d);
    const all = [...zones, [sill, head, 'Livery', cream], ...over];
    for (const s of pm) { for (const [v0, v1, k, col] of all) { const o = s < 0 ? [0, a] : [T - a, T]; patch(k, col, S, ...o, v0, v1, 0, 3, 1); if (v0 !== sill) patch(k, col, S, ...(s < 0 ? [a, c - .5] : [c + .5, T - a]), v0, v1); } const r = s < 0 ? [a, c - .5] : [c + .5, T - a]; window(S, [...r, sill, head], [r[0] + .08, r[1] - .08, sill + .1, head - .06], .08, { hopper: false }); }
    patch('Red', red, S, c - .5, c + .5, 3.0, eave); patch('Livery', white, S, c - .5, c + .5, eave, top); patch('Trim', under, S, c - .5, c + .5, y0, 1.0);
    // bellows and communicating door
    const ring = (w, z) => { const h = loop([-w, w, .98, 3.02 + (w - .5)], .1, 0, 2); return h.map(([x, y]) => V(x, y, z)); };
    const fold = Array.from({ length: 7 }, (_, i) => ring(i % 2 ? .585 : .52, HL - .01 + i * .032)); grid('Rubber', 0x25282a, fold, { closed: true, flat: true }); const inn = ring(.45, HL + .18); const last = fold.at(-1);
    for (let i = 0; i < inn.length; i++) { const j = (i + 1) % inn.length; B.facing('Chassis', mid, [last[i], last[j], inn[j], inn[i]], Z); B.quad('Rubber', 0x25282a, inn[i], inn[j], inn[j].clone().setZ(HL - .1), inn[i].clone().setZ(HL - .1)); }
    box('Trim', 0xb9b4a6, 0, 1.45, HL - .1, .92, .98, .05); for (const s of pm) box('Trim', 0xb9b4a6, s * .38, 2.45, HL - .1, .16, 1.1, .05); patch('Glass', 0x92a4a6, (u, v, d) => V(u, v, HL - .1 + d), -.3, .3, 1.94, 2.95);
    // round buffers, drawbar and jumpers
    for (const s of pm) { turn('Chassis', iron, V(s * .86, .98, HL - .06), Z, [[0, .1], [.03, .1], [.03, .062], [.15, .062], [.15, .045, steel, 'Steel'], [.19, .045, steel, 'Steel'], [.19, .135], [.205, .14], [.225, .12, steel, 'Steel'], [.235, 0, steel, 'Steel']], 12); tube('Rubber', black, new THREE.CatmullRomCurve3([[.4, .86, -.05], [.42, .6, .1], [.5, .5, .17]].map(([x, y, d]) => V(s * x, y, HL + d))).getPoints(4), .026, 4, false); tube('Zinc', steel, [V(s * 1.02, 1.25, HL), V(s * 1.02, 1.28, HL + .06), V(s * 1.02, 2.9, HL + .06), V(s * 1.02, 2.93, HL)], .013, 5, false); }
    box('Chassis', iron, 0, .66, HL - .05, .22, .18, .48, .015); box('Chassis', iron, 0, .84, HL - .1, 2.2, .16, .14);
    for (let i = 0; i < 7; i++) bar('Zinc', steel, V(-.98, 1.35 + i * .3, HL + .05), V(-.7, 1.35 + i * .3, HL + .05), .022, .022, Y, false); tube('Zinc', steel, [V(-.7, 1.2, HL + .05), V(-.7, 3.3, HL + .05)], .013, 5, false);
  }
  const end = k => k === 'gang' ? gangway() : nosing(k);
  end(kinds[0]); at(turnY, () => end(kinds[1]));

  // ---- roof shell, floor, ceiling
  const steps = [[.05, top, .206, 0], [.075, 3.43, .25, .03], [.13, 3.5, .33, .07], [.25, 3.59, .46, .12], [.44, 3.69, .68, .17], [.7, 3.78, 1.0, .22], [.97, 3.835, 1.4, .26], [1.283, 3.86, 1.8, .3]];
  const ringAt = ([is, y, ic, ig], nc = 5, nm = 4) => {
    const pts = []; [kinds[1], kinds[0]].forEach((k, e) => {
      const E = shape(k), s = e ? 1 : -1, R0 = E.R, F = { ...E, R: Math.max(R0 - is, .001) }, h = W - is - F.R, a = Math.PI / 2, ie = k === 'gang' ? ig : ic;
      const put = (x, z, nz) => pts.push(V(s * x, y, s * (E.L + z + E.bow * (1 - (x / W) ** 2) - ie * mix(nz, 1, step(0, R0 * 1.6, is - .05)))));
      for (let i = 0; i <= nc; i++) { const t = a * i / nc; put(-h - F.R * Math.cos(t), -R0 + (is < R0 ? F.R : .001) * Math.sin(t) + (is > R0 ? 0 : 0) + Math.min(is, R0) * Math.sin(t), Math.sin(t)); }
      for (let i = 1; i < nm; i++) put(mix(-h, h, i / nm), 0, 1);
      for (let i = 0; i <= nc; i++) { const t = a * i / nc; put(h + F.R * Math.sin(t), -R0 + F.R * Math.cos(t) + Math.min(is, R0) * Math.cos(t), Math.cos(t)); }
    });
    return pts;
  };
  // -z end first: its left-to-right order runs from +x to -x, then the +z end from -x to +x.
  grid('Roof', (i) => i < 1 ? 0xe9e8e2 : 0x969b9b, steps.map(s => ringAt(s)), { closed: true });
  box('Trim', 0x8a837a, 0, 1.0, 0, 2.4, .12, 13.2); box('Chassis', iron, 0, .87, 0, 2.3, .12, 13.5); box('Trim', 0xdcd8cc, 0, 3.3, 0, 2.36, .06, 13.0);
  for (const s of pm) box('Saloon', 0xe6e2d6, s * .5, 3.245, 0, .14, .05, 9.6);

  // ---- saloon: long benches, screens, grab rails
  const cloth = 0x7c2f2c;
  for (const s of pm) {
    for (const [z, l] of [[0, 7.0], ...(kinds[0] === 'gang' ? [[6.1, 1.7]] : []), ...(kinds[1] === 'gang' ? [[-6.1, 1.7]] : [])]) {
      box('Trim', 0x77726a, s * 1.0, 1.24, z, .36, .34, l); box('Fabric', cloth, s * .94, 1.46, z, .5, .1, l, .03); box('Fabric', cloth, s * 1.13, 1.74, z, .1, .46, l, .03);
      for (const e of pm) { box('Trim', 0xc9c2b2, s * .95, 1.75, z + e * (l / 2 + .03), .5, 1.1, .03); tube('Steel', steel, [V(s * .7, 1.06, z + e * (l / 2 + .03)), V(s * .7, 3.28, z + e * (l / 2 + .03))], .018, 4, false); }
    }
    tube('Steel', steel, [V(s * .72, 2.86, -4.9), V(s * .72, 2.86, 4.9)], .015, 4, false);
    for (let i = 0; i < 6; i++) { const z = (i - 2.5) * 1.05; bar('Trim', 0xd8d2c2, V(s * .72, 2.86, z), V(s * .72, 2.6, z), .06, .02, X, false); }
  }

  // ---- roof equipment
  const roofAt = x => { const q = W - Math.abs(x); for (let i = 1; i < steps.length; i++) if (steps[i][0] >= q) return mix(steps[i - 1][1], steps[i][1], (q - steps[i - 1][0]) / (steps[i][0] - steps[i - 1][0])); return 3.86; };
  const pz = 3.55, acz = pantograph ? -1.0 : 0;
  {
    const rr = (w, l, y, r) => loop([-w, w, -l, l], r, 0, 3).map(([x, z]) => V(x, y, acz - z));
    grid('Roof', 0xcfd2d0, [rr(.8, 1.5, 3.68, .1), rr(.82, 1.52, 3.86, .1), rr(.82, 1.52, 4.05, .1)], { closed: true }); const l = rr(.72, 1.42, 4.12, .1); grid('Roof', 0xcfd2d0, [rr(.82, 1.52, 4.05, .1), l], { closed: true, flat: true }); for (let i = 2; i < l.length; i++) B.facing('Roof', 0xcfd2d0, [l[0], l[i - 1], l[i]], Y);
    for (const s of pm) {
      turn('Trim', mid, V(0, 4.11, acz + s * .72), Y, [[0, .5], [.06, .48], [.06, .43], [.015, .42, black], [.015, 0, black]], 14); turn('Trim', mid, V(0, 4.13, acz + s * .72), Y, [[0, .11], [.04, 0]], 6);
      for (let i = -2; i <= 2; i++) { const x = i * .16; bar('Steel', steel, V(x, 4.17, acz + s * .72 - Math.sqrt(.21 - x * x)), V(x, 4.17, acz + s * .72 + Math.sqrt(.21 - x * x)), .014, .014, Y, false); }
      for (const z of [-.72, .72]) { box('Trim', iron, s * .815, 3.94, acz + z, .06, .16, 1.2); for (let i = 0; i < 4; i++) bar('Roof', 0xb6b9b6, V(s * .855, 3.885 + i * .038, acz + z - .58), V(s * .855, 3.88 + i * .032, acz + z + .58), .012, .03, V(.3, 1, 0), false); }
      // walkway boards, conduits, ventilators
      for (const z of [-4.6, 1.75].map(q => pantograph ? q : q === 1.75 ? 4.6 : q)) { const l = pantograph && z > 0 ? 1.7 : 3.4; box('Roof', 0x7c8182, s * .55, 3.875, z, .34, .04, l); for (const q of [-.38, .38]) box('Roof', 0x5f6364, s * .55, 3.82, z + q * l, .3, .09, .05); }
      tube('Zinc', steel, [V(s * .93, 3.72, -5.6), V(s * .93, 3.72, 5.4)], .022, 4); for (let i = 0; i < 4; i++) box('Zinc', steel, s * .93, 3.715, -5.0 + i * 3.3, .1, .06, .05);
    }
    for (const z of pantograph ? [-3.3, -5.4] : [-3.3, -5.4, 3.3, 5.4]) { box('Roof', 0xaeb2af, 0, 3.92, z, .52, .16, .62, .04); box('Roof', 0xaeb2af, 0, 4.0, z, .62, .035, .72, .01); }
    box('Roof', 0x8f9492, 0, 3.92, pantograph ? 1.25 : 2.2, .7, .18, .42, .03);
    for (const z of [-5.95, -2.7, .75, 5.6]) { const a = [-1.06, -.75, -.36, .36, .75, 1.06].map(x => V(x, roofAt(x) + .008, z)); for (let i = 1; i < a.length; i++) bar('Roof', 0xa3a8a7, a[i - 1], a[i], .035, .02, Y, false); }
  }
  if (pantograph) {                                                          // single-arm pantograph; collector strip at 4.79 m
    const z = pz, by = 4.03, frameC = 0x7d8386, arm = 0x9a2c1c;
    for (const s of pm) for (const e of pm) { turn('Porcelain', 0x6a3b22, V(s * .42, 3.78, z + e * .62), Y, [[0, .05], [.05, .088], [.08, .05], [.13, .088], [.16, .05], [.22, .03]], 7); box('Roof', 0x5f6364, s * .42, 3.8, z + e * .62, .2, .07, .2); }
    for (const s of pm) bar('Chassis', frameC, V(s * .42, by, z - .74), V(s * .42, by, z + .74), .06, .07, Y); for (const e of [-.62, 0, .62]) bar('Chassis', frameC, V(-.42, by, z + e), V(.42, by, z + e), .06, .06, Y);
    const hinge = V(0, by + .06, z + .5), knee = V(0, 4.36, z - .62), pan = V(0, 4.68, z + .12);
    tube('Chassis', frameC, [hinge.clone().add(V(-.2, 0, 0)), hinge.clone().add(V(.2, 0, 0))], .055, 8);
    tube('Chassis', arm, [hinge, knee], [.045, .034], 8); tube('Chassis', frameC, [V(.1, by + .02, z + .3), knee.clone().add(V(.07, -.05, .05))], .014, 5); tube('Steel', steel, [knee.clone().add(V(-.13, 0, 0)), knee.clone().add(V(.13, 0, 0))], .03, 8);
    for (const s of pm) tube('Chassis', arm, [knee.clone().add(V(s * .09, 0, 0)), V(s * .3, 4.68, z + .1)], [.02, .014], 6); bar('Chassis', frameC, V(-.31, 4.68, z + .1), V(.31, 4.68, z + .1), .03, .03, Y);
    for (const s of pm) { bar('Zinc', steel, V(s * .3, 4.68, z - .1), V(s * .3, 4.68, z + .3), .025, .03, Y); for (const e of [-.08, .28]) bar('Zinc', steel, V(s * .3, 4.68, z + e), V(s * .3, 4.755, z + e), .02, .02, X, false); tube('Zinc', steel, [V(s * .22, by + .05, z + .52), V(s * .22, by + .07, z + .02)], .03, 8); }
    for (const e of [-.08, .28]) { const pts = [[-.86, 4.56], [-.8, 4.66], [-.68, 4.74], [-.52, 4.768], [.52, 4.768], [.68, 4.74], [.8, 4.66], [.86, 4.56]].map(([x, y]) => V(x, y, z + e)); for (let i = 1; i < pts.length; i++) bar(i === 4 ? 'Copper' : 'Zinc', i === 4 ? 0x6b5a4c : steel, pts[i - 1], pts[i], .045, .044 - (i === 4 ? 0 : .012), Y, i === 1 || i === 7); }
    tube('Rubber', black, [V(.4, by, z - .5), V(.62, 4.0, z - .72), V(.66, 3.86, z - 1.0), V(.62, 3.86, z - 2.0)], .025, 6);
    box('Roof', 0x8f9492, -.55, 3.93, z - 1.42, .34, .22, .46, .03); turn('Porcelain', 0x6a3b22, V(.42, 3.83, z - 1.42), Y, [[0, .06], [.05, .08], [.08, .05], [.12, .08], [.15, .05], [.19, .08], [.26, 0]], 7);
  }

  // ---- underfloor equipment between the bogies
  for (const s of pm) bar('Chassis', iron, V(s * .98, .79, -7.0), V(s * .98, .79, 7.0), .12, .2, Y);
  const cover = (s, z, w, y, h, d, col, n) => { box('Chassis', col, s * (1.14 - d / 2), y, z, d, h, w, .02); for (let i = 0; i < n; i++) { const q = z + (i - (n - 1) / 2) * w / n; box('Chassis', mid, s * 1.155, y, q, .035, h - .09, w / n - .07); box('Steel', steel, s * 1.18, y - h * .28, q, .02, .05, .09); } for (const e of pm) bar('Chassis', iron, V(s * .95, y + h / 2 - .01, z + e * w * .36), V(s * .95, .86, z + e * w * .36), .08, .03, X, false); };
  function resistor(s, z, w) {                                              // ribbed grid bank in an open frame
    box('Chassis', iron, s * .82, .53, z, .5, .34, w - .08); for (const y of [.35, .71]) bar('Chassis', under, V(s * 1.09, y, z - w / 2), V(s * 1.09, y, z + w / 2), .09, .045, Y); for (const e of pm) box('Chassis', under, s * .84, .53, z + e * w / 2, .58, .42, .04);
    const n = Math.round(w / .13); for (let i = 1; i < n; i++) bar('Zinc', 0x8f8578, V(s * 1.09, .38, z - w / 2 + i * w / n), V(s * 1.09, .68, z - w / 2 + i * w / n), .02, .05, X, false);
    for (const y of [.46, .6]) bar('Porcelain', 0x8d877a, V(s * 1.085, y, z - w / 2 + .03), V(s * 1.085, y, z + w / 2 - .03), .02, .02, Y, false);
  }
  const tank = (s, z, l, r, y, col) => { const x = s * (1.12 - r); turn('Chassis', col, V(x, y, z - l / 2), Z, [[0, 0], [.02, r * .65], [.09, r], [l - .09, r], [l - .02, r * .65], [l, 0]], 10); for (const e of pm) { turn('Chassis', iron, V(x, y, z + e * l * .28 - .025), Z, [[0, r + .014], [.05, r + .014]], 10); bar('Chassis', iron, V(x, y + r * .8, z + e * l * .28), V(x, .86, z + e * l * .28), .05, .05, X, false); } };
  resistor(1, 1.5, 1.7); resistor(-1, -1.5, 1.7);
  cover(1, -.35, 1.5, .52, .46, .62, under, 2); cover(-1, .5, 1.7, .5, .5, .62, under, 2); tank(1, -1.8, 1.05, .19, .56, 0x5b6163); tank(-1, 2.05, 1.0, .2, .56, 0x5b6163);
  box('Chassis', 0x4d5355, 0, .56, 0, .7, .36, 1.6, .03); turn('Chassis', 0x50575a, V(.1, .5, 1.0), Z, [[0, .2], [.7, .2]], 8);
  // water and sand gear beside the outer bogie ends
  for (const s of pm) for (const e of pm) { box('Chassis', 0x5b6163, s * .98, .62, e * 6.05, .26, .3, .5, .03); turn('Steel', steel, V(s * 1.0, .77, e * 6.05), Y, [[0, .05], [.05, .05], [.05, 0]], 6); tube('Rubber', black, [V(s * .92, .5, e * 5.95), V(s * .84, .34, e * 5.75), V(s * .74, .08, e * 5.52)], .017, 4, false); }
  for (const s of pm) { tube('Zinc', 0x8b8f8e, [V(s * .86, .7, -2.6), V(s * .86, .7, 2.6)], .024, 5); tube('Rubber', black, [V(s * .8, .76, -6.6), V(s * .8, .76, 6.6)], .02, 4); }

  // ---- bogies, 8.0 m centres, 2.0 m wheelbase, 0.86 m wheels
  const wr = .43;
  for (const c of [-4, 4]) at(move(0, 0, c), () => {
    box('Chassis', iron, 0, .56, 0, 1.7, .24, .5, .03); for (const e of pm) bar('Chassis', iron, V(-1.0, .6, e * 1.42), V(1.0, .6, e * 1.42), .1, .12, Y);
    for (const e of pm) {
      const z = e * 1.0; turn('Chassis', iron, V(-1.02, wr, z), X, [[0, .06], [2.04, .06]], 6);
      for (const s of pm) at(s > 0 ? move(0, 0, 0) : flipX, () => turn('Chassis', 0x54483e, V(0, wr, z), X, [[.675, .1], [.675, wr + .026], [.706, wr + .026, steel, 'Tread'], [.722, wr, steel, 'Tread'], [.808, wr - .008, steel, 'Tread'], [.79, wr - .075, 0x6b6a66], [.79, .12]], 14));
      turn('Chassis', under, V(-.3, wr + .02, z - e * .33), X, [[0, 0], [0, .22], [.6, .22], [.6, 0]], 6);  // traction motor
      for (const s of pm) {
        box('Chassis', under, s * 1.0, wr, z, .2, .26, .3, .03); turn('Chassis', mid, V(s * 1.08, wr, z), V(s, 0, 0), [[0, .11], [.06, .105], [.08, 0]], 8);
        for (const q of pm) { turn('Chassis', 0x6e6a60, V(s, .44, z + q * .22), Y, [[.0, .075], [.04, .055], [.21, .062]], 5); }
        box('Chassis', iron, s * .77, wr, z - e * .5, .09, .24, .07);              // tread brake
      }
    }
    for (const s of pm) {
      // side frame, dropped between the axles
      at(s > 0 ? move(0, 0, 0) : flipX, () => prism('Chassis', under, V(.94, 0, 0), V(1.06, 0, 0), [[-1.5, .65], [-.66, .65], [-.42, .47], [.42, .47], [.66, .65], [1.5, .65], [1.5, .75], [.6, .77], [.36, .62], [-.36, .62], [-.6, .77], [-1.5, .75]].map(([z, y]) => [-z, y]).reverse(), Y));
      turn('Rubber', 0x2a2d2f, V(s * .98, .62, 0), Y, [[0, .16], [.07, .225], [.14, .17], [.15, .2, iron, 'Chassis'], [.2, .2, iron, 'Chassis']], 10);          // air spring
      tube('Chassis', mid, [V(s * 1.13, .5, .42), V(s * 1.13, .8, .56)], .035, 6, false); tube('Rubber', black, [V(s * 1.09, .74, -.95), V(s * 1.13, .6, -.5), V(s * 1.1, .72, -.1), V(s * 1.0, .85, .1)], .016, 4, false);
    }
  });
  group.userData = { length: 2 * HL, couplingPitch: 2 * HL + .37, bogieCentres: 8, wheelRadius: wr, contactHeight: 4.79 };
  return B.finish(group);
}

// ---------------------------------------------------------------- overhead line
// span > 0 adds the wires from -span/2 to +span/2, so that equally spaced poles join up; span = 0 leaves them out.
export function buildCatenaryPole(span = 0) {
  const group = new THREE.Group(), B = builder(finishes()); group.name = 'Catenary pole';
  const { box, bar, tube, turn } = B, px = 2.6, H = 7.9, wire = 4.8, mess = 5.75, clayB = 0x5c3420, zc = 0xa2a7a8;
  turn('Spun', 0xc3c3bd, V(px, -1.8, 0), Y, [[0, .185], [1.8 + H, .115], [1.83 + H, .1], [1.84 + H, 0]], 20);
  turn('Spun', 0xb7b6ae, V(px, -1.4, 0), Y, [[0, .42], [1.18, .42], [1.24, .36], [1.26, .17]], 16);
  const rad = y => mix(.185, .115, (y + 1.8) / (1.8 + H));
  const band = y => { const r = rad(y); turn('Zinc', zc, V(px, y - .035, 0), Y, [[0, r], [0, r + .012], [.07, r + .012], [.07, r]], 16); box('Zinc', zc, px - r - .05, y, 0, .11, .06, .07); for (const e of pm) box('Zinc', zc, px, y, e * (r + .035), .05, .07, .06); };
  const insulator = (a, b, r = .06) => { const n = 4, L = a.distanceTo(b), p = [[0, .022], [.03, .022]]; for (let i = 0; i < n; i++) { const q = .04 + (L - .08) * i / n, w = (L - .08) / n; p.push([q, .03], [q + w * .4, r], [q + w * .7, .03]); } p.push([L - .03, .022], [L, .022]); turn('Porcelain', clayB, a, b.clone().sub(a), p, 10); };
  const stick = (a, b, r, ins = 0) => { if (ins) { const c = a.clone().lerp(b, ins / a.distanceTo(b)); insulator(a, c); a = c; } tube('Zinc', zc, [a, b], r, 8); };
  const yt = 6.05, yb = 5.02; band(yt); band(yb); band(7.1);
  const root = y => V(px - rad(y) - .09, y, 0), nose = V(-.02, 5.62, 0);
  stick(root(yb), nose, .027, .42); stick(root(yt), nose.clone().add(V(.12, .02, 0)), .02, .36);        // strut and top tie
  // messenger clamp, registration arm, drop bracket, steady arm
  box('Zinc', zc, 0, mess - .1, 0, .06, .16, .1); box('Zinc', zc, 0, mess - .02, 0, .05, .05, .2);
  const mid = root(yb).lerp(nose, .42), reg = V(-.62, 5.2, 0); stick(V(mid.x, mid.y - .0, 0), V(mid.x, 5.2, 0), .016); stick(V(1.95, 5.2, 0), reg, .02);
  tube('Zinc', zc, [V(-.55, 5.2, 0), V(-.55, 5.0, 0)], .014, 6); tube('Zinc', zc, [V(-.55, 5.0, 0), V(-.3, 5.0, 0), V(-.04, wire + .05, 0)], .012, 6); box('Copper', 0x8a5f3e, 0, wire + .03, 0, .06, .05, .07); stick(V(-.05, 5.2, 0), V(-.05, 5.62, 0), .008);
  // feeder arm at the pole head
  bar('Zinc', zc, V(px - .75, 7.1, .16), V(px + .75, 7.1, .16), .07, .07, Y); for (const s of pm) { bar('Zinc', zc, V(px + s * .6, 7.08, .16), V(px + s * .1, 6.72, .13), .04, .02, Z); insulator(V(px + s * .66, 7.13, .16), V(px + s * .66, 7.36, .16), .055); }
  band(6.72);
  if (span > 0) {
    const n = 24, z = i => mix(-span / 2, span / 2, i / n), sag = Math.min(.55, span * span / 5200), path = (x, f) => Array.from({ length: n + 1 }, (_, i) => V(x, f(Math.abs(z(i)) / (span / 2)), z(i)));
    const my = t => mess - sag * (1 - (1 - t) ** 2), near = 2.2 / (span / 2);
    tube('Copper', 0x7d6a56, path(0, my), .0085, 6, false); tube('Copper', 0x9a6b48, [V(0, wire, -span / 2), V(0, wire, 0), V(0, wire, span / 2)], .0075, 6, false);
    const d = Math.max(4, 2 * Math.round(span / 10)); for (let i = 0; i < d; i++) { const q = mix(-span / 2, span / 2, (i + .5) / d); bar('Copper', 0x7d6a56, V(0, wire, q), V(0, my(Math.abs(q) / (span / 2)), q), .007, .007, X, false); }
    for (const s of pm) tube('Rubber', 0x34383a, path(px + s * .66, t => 7.37 - sag * 1.1 * (1 - (1 - t) ** 2)), .011, 6, false);
  }
  group.userData = { poleX: px, contactHeight: wire, messengerHeight: mess };
  return B.finish(group);
}
