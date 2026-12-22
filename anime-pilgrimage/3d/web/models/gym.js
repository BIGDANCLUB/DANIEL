import * as THREE from 'three';

// Working frame: across the arena, up, along the trusses. Bake the change
// of coordinates into each batch so that the returned group is site-local.
const angle = 0.287;
const P = (u, v, h = 0) => new THREE.Vector3(u, h, v);

const height = (p, h) => P(p.x, p.z, h);
const up = P(0, 0, 1),
  down = P(0, 0, -1);
const diff = (a, b) => a.clone().sub(b);
const mix = (a, b, t) => a.clone().lerp(b, t);
const lerp = (a, b, t) => a + t * (b - a);
const range = (n, a = 0, b = 1) => Array.from({ length: n + 1 }, (_, i) => lerp(a, b, i / n));
const metal = new THREE.Color(0xc3cbd1);
const trim = new THREE.Color(0xd4dadd);
const zinc = new THREE.Color(0x929faa);
const sill = new THREE.Color(0x667582);
const shadow = new THREE.Color(0x354252);
const glass = new THREE.Color(0x354757);
const cement = new THREE.Color(0xc7c5bc);
const stone = new THREE.Color(0xadaea9);
const shade = (c, k) => c.clone().multiplyScalar(k);
const tone = (c, i, j, strength = 0.03) => shade(c, 1 + strength * Math.sin(i * 76.89 + j * 39.24 + 2.4));

// Small non-indexed batches allow both crisp folds and smooth skins,
// including colour breaks without normal breaks at sheet boundaries.
class Batch {
  positions = [];
  normals = [];
  colors = [];
  uvs = [];

  tri(a, b, c, color, out, na, nb, nc) {
    const n = diff(b, a).cross(diff(c, a));
    if (n.lengthSq() < 1e-16) return;
    n.normalize();
    if (n.dot(out) < 0) {
      n.negate();
      [b, c] = [c, b];
      [nb, nc] = [nc, nb];
    }
    // Metric planar charts for trim and walls. Sheet vertices can also
    // carry developed coordinates, e.g. distance around the small hall.
    const axis = Math.abs(n.y) > 0.65 ? null : up.clone().cross(n).normalize();
    const vertical = axis && n.clone().cross(axis);
    for (const p of [a, b, c]) {
      this.positions.push(p.x, p.y, p.z);
      if (na && p.sheet) this.uvs.push(...p.sheet);
      else if (axis) this.uvs.push(axis.dot(p), vertical.dot(p));
      else this.uvs.push(p.x, p.z);
    }
    for (const v of [na || n, nb || n, nc || n]) {
      this.normals.push(v.x, v.y, v.z);
      this.colors.push(color.r, color.g, color.b);
    }
  }

  quad(a, b, c, d, color, out) {
    this.tri(a, b, c, color, out);
    this.tri(a, c, d, color, out);
  }

  // Closed rectangular section, with its width along lateral.
  beam(a, b, w, h, color, lateral) {
    const axis = diff(b, a).normalize();
    const side = lateral ? lateral.clone() : up.clone().cross(axis);
    if (side.lengthSq() < 1e-8) side.set(1, 0, 0);
    side.addScaledVector(axis, -axis.dot(side)).normalize();
    const top = axis.clone().cross(side).normalize();
    const ring = (p) =>
      [
        [1, 1],
        [-1, 1],
        [-1, -1],
        [1, -1],
      ].map(([s, t]) =>
        p
          .clone()
          .addScaledVector(side, (s * w) / 2)
          .addScaledVector(top, (t * h) / 2),
      );
    const A = ring(a),
      B = ring(b);
    this.quad(...A, color, axis.clone().negate());
    this.quad(...B, color, axis);
    for (let i = 0; i < 4; ++i) {
      const j = (i + 1) % 4;
      this.quad(A[i], A[j], B[j], B[i], color, diff(mix(A[i], A[j], 0.5), a));
    }
  }

  polygon(points, h, color, out = up) {
    const contour = points.map((p) => new THREE.Vector2(p.x, p.z));
    const cap = points.map((p) => height(p, h));
    for (const [a, b, c] of THREE.ShapeUtils.triangulateShape(contour, []))
      this.tri(cap[a], cap[b], cap[c], color, out);
  }

  finish(group, name, material) {
    const geo = new THREE.BufferGeometry();
    for (const [key, list] of [
      ['position', this.positions],
      ['normal', this.normals],
      ['color', this.colors],
    ])
      geo.setAttribute(key, new THREE.Float32BufferAttribute(list, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(this.uvs, 2));
    geo.rotateY(angle).translate(-1.615, 0, -1.305);
    const mesh = new THREE.Mesh(geo, material);
    mesh.name = name;
    mesh.userData.slot = name;
    mesh.castShadow = mesh.receiveShadow = true;
    group.add(mesh);
  }
}

const lift = (p, y) => height(p, p.y + y);
const last = (a) => a[a.length - 1];
const clamp = (x) => Math.max(0, Math.min(x, 1));
const ease = (x) => clamp(x) ** 2 * (3 - 2 * clamp(x));

// Grid boundaries coincide with physical folds. Differentiate within
// each patch, keeping the normal continuous across sheet colour changes.
function skin(batch, rows, color) {
  const n = rows.length - 1,
    m = rows[0].length - 1;
  const ns = rows.map((r, i) =>
    r.map((p, j) => {
      if (p.normal) return p.normal;
      const a = diff(rows[Math.min(i + 1, n)][j], rows[Math.max(i - 1, 0)][j]);
      const b = diff(r[Math.min(j + 1, m)], r[Math.max(0, j - 1)]);
      const v = a.cross(b).normalize();
      return v.y < 0 ? v.negate() : v;
    }),
  );
  for (let i = 0; i < n; i++)
    for (let j = 0; j < m; j++) {
      const a = rows[i],
        b = rows[i + 1],
        f = ns[i],
        g = ns[i + 1],
        c = color(i, j);
      batch.tri(a[j], a[j + 1], b[j + 1], c, up, f[j], f[j + 1], g[j + 1]);
      batch.tri(a[j], b[j + 1], b[j], c, up, f[j], g[j + 1], g[j]);
    }
}

// Sweep one continuous section, with shared mitres and only two end caps.
function rail(batch, path, w, h, c, offset = 0, normal = () => up) {
  let prev;
  path.forEach((p, i) => {
    const dir = diff(path[Math.min(i + 1, path.length - 1)], path[Math.max(0, i - 1)]).normalize();
    const side = normal(p).clone().cross(dir).normalize();
    const top = dir.clone().cross(side).normalize();
    const ring = [
      [-1, -1],
      [1, -1],
      [1, 1],
      [-1, 1],
    ].map(([u, v]) =>
      p
        .clone()
        .addScaledVector(side, (u * w) / 2)
        .addScaledVector(top, offset + (v * h) / 2),
    );
    if (prev)
      for (let j = 0; j < 4; j++) {
        const k = (j + 1) % 4;
        const out = [top.clone().negate(), side, top, side.clone().negate()][j];
        batch.quad(prev[j], prev[k], ring[k], ring[j], c, out);
      }
    if (!i || i === path.length - 1) batch.quad(...ring, c, i ? dir : dir.negate());
    prev = ring;
  });
}
function seam(batch, path, major = false) {
  rail(
    batch,
    path,
    major ? 0.105 : 0.043,
    major ? 0.145 : 0.094,
    major ? zinc : shade(metal, 0.9),
    major ? 0.027 : 0.013,
    (p) => p.normal || up,
  );
}

function skirt(batch, path, lower, c, out) {
  for (let i = 1; i < path.length; i++) {
    const a = path[i - 1],
      b = path[i];
    batch.quad(a, b, lower(b), lower(a), c, out);
  }
}

// Walk clockwise in plan. Return the flashing to an inset window line,
// then drop a clerestory, sill and concrete drum beneath it.
function facade({ wall, frame, glass: windows }, edge, inner, base = 0, maxPane = 3.25) {
  const back = edge.map((p) => lift(inner(p), -0.68));
  const sillLine = back.map((p) => height(p, Math.max(base + 0.92, p.y - maxPane - 0.58)));
  let run = 0,
    bay = 0;
  for (let i = 1; i < edge.length; i++) {
    const a = edge[i - 1],
      b = edge[i],
      p = back[i - 1],
      q = back[i],
      x = sillLine[i - 1],
      y = sillLine[i];
    const along = diff(b, a);
    along.y = 0;
    const out = up.clone().cross(along).normalize();
    frame.quad(a, b, lift(b, -0.4), lift(a, -0.4), metal, out);
    frame.quad(lift(a, -0.4), lift(b, -0.4), q, p, zinc, down);
    frame.quad(p, q, lift(q, -0.25), lift(p, -0.25), sill, out);
    windows.quad(
      lift(p, -0.25),
      lift(q, -0.25),
      lift(y, 0.22),
      lift(x, 0.22),
      tone(glass, bay, 1, 0.08),
      out,
    );
    frame.quad(x, y, lift(y, 0.22), lift(x, 0.22), zinc, out);
    wall.quad(x, y, height(y, base + 0.48), height(x, base + 0.48), cement, out);
    wall.quad(
      height(x, base + 0.48),
      height(y, base + 0.48),
      height(y, base),
      height(x, base),
      stone,
      out,
    );
    const l = along.length();
    while (run < l) {
      const t = run / l,
        pier = bay++ % 4 === 0;
      const lo = mix(x, y, t).addScaledVector(out, pier ? 0.15 : 0.045);
      const hi = height(lo, lerp(p.y, q.y, t) - 0.09);
      if (pier) wall.beam(height(lo, base + 0.04), hi, 0.36, 0.42, stone, along);
      else frame.beam(lift(lo, 0.095), hi, 0.095, 0.19, zinc, along);
      run += 1.86;
    }
    run -= l;
  }
}

// p = absolute transverse offset, q = distance south along a keel.
// Robust even-power fits to sheet returns away from truss and vent tops.
function crown(p, q) {
  const t = (q / 40) ** 2;
  return 22.87 - 0.0692 * p - (14.711 - 0.00836 * p) * t - 2.386 * t * t;
}
function width(q) {
  const t = (q / 40) ** 2;
  return 37.22 - 15.69 * t + 2.55 * t * t - 5.55 * t ** 3;
}
function wing(p, q) {
  const t = (q / 40) ** 2,
    d = p - 18;
  return 22.29 - 0.533 * d - 15.04 * t - 0.342 * t * t - 1.904 * t ** 3 + 0.051 * d * t - 0.00082 * d * d;
}
const inside = 15.6,
  outside = 18.25;
function wings(b, s) {
  const path = range(120, -40, 40).map((q) =>
    range(10, outside, width(q)).map((p) => P(s * p, q, wing(p, q))),
  );
  skin(b.roof, path, (i, j) => tone(metal, Math.floor(i / 10), 0, 0.036));
  for (let i = 1; i < 120; i++) seam(b.roof, path[i], i % 10 === 0);
  const edge = path.map(last);
  rail(
    b.frame,
    edge.map((p) => lift(p, -0.13)),
    0.24,
    0.32,
    zinc,
  );
  facade(b, s > 0 ? edge : edge.slice().reverse(), (p) => P(p.x * 0.967, p.z * 0.978, p.y));
  for (const row of [path[0], last(path)]) {
    const a = last(row),
      c = P(a.x * 0.967, a.z * 0.978, a.y - 0.68);
    skirt(b.wall, row, (p) => height(p, 0), stone, P(0, a.z));
    skirt(b.wall, [lift(a, -0.4), c], (p) => height(p, 0), stone, P(s, 0));
  }
}

const northBreak = (p) => 22.21 + 0.483 * p - 0.00475 * p * p;
const hip = (p, q) => 19.588 - 0.2514 * p + 0.06506 * q;
const northRidge = (p) => 38.38 - 0.616 * p;
const northLip = (p) => 39.48 - 0.016 * p * p + 2.55 * ease((p - 12) / 3.6);
const southBreak = (p) => 35.45 - 0.83 * p;
const southLip = (p) => 37.26 + 0.107 * p;
function apron(p, q) {
  const a = q - 35;
  return 14.434 - 0.2176 * p - 0.3632 * a - 0.0078 * p * p - 0.02619 * p * a - 0.01205 * a * a;
}
function hood(p, q) {
  const r = northRidge(p),
    d = -q - r;
  const h = hip(p, -r) - d * (0.89 + 0.018 * p + 0.04 * d);
  return lerp(h, crown(p, q) - 0.26, ease((p - 12.3) / 3.3) * ease(d / 2));
}
function centre(b, s) {
  // Each row runs downhill along one strip. The south fold has an
  // exposed triangular upstand, while the north hips meet edge to edge.
  const rows = range(24, 0, inside).map((p) => {
    const point = (q, y) => P(s * p, q, y);
    const a = -northBreak(p),
      r = -northRidge(p),
      k = southBreak(p);
    const upper = (q) =>
      lerp(crown(p, 22.2), 20.032 - 0.054 * p - 0.08477 * k - 0.00111 * p * p, (q - 22.2) / (k - 22.2));
    const core = [...range(7, a, -22.1).slice(0, -1), ...range(46, -22.1, 22.2)].map((q) =>
      point(q, crown(p, q)),
    );
    const triangle = range(8, r, a).map((q) => point(q, hip(p, q)));
    triangle[8] = core[0];
    return [
      range(8, -northLip(p), r).map((q) => point(q, hood(p, q))),
      triangle,
      core,
      range(6, 22.2, k).map((q) => point(q, upper(q))),
      range(14, k, southLip(p)).map((q) => point(q, apron(p, q))),
    ];
  });
  for (let i = 0; i < 5; i++) {
    const patch = rows.map((r) => r[i]);
    skin(b.roof, patch, (j, k) => tone(metal, i === 2 ? Math.floor((k - 7) / 6) : i + 10, j, 0.019));
    if (i === 4) for (const path of patch.slice(1, -1)) seam(b.roof, path);
    if (i === 2)
      rail(
        b.frame,
        [mix(patch[0][30], patch[1][30], 0.15), ...patch.slice(1).map((r) => r[30])],
        0.14,
        0.165,
        zinc,
        0.03,
      );
    skirt(b.frame, last(patch), (p) => height(p, 0), sill, P(s, 0));
  }
  for (const r of rows.slice(1, -1))
    seam(b.roof, [...r[0].slice(0, -1), ...r[1].slice(0, -1), ...r[2].slice(0, -1), ...r[3]]);
  const fold = rows.map((r) => last(r[3]));
  rail(b.roof, fold, 0.21, 0.18, trim, 0.035);
  for (let i = 1; i < rows.length; i++) {
    const a = rows[i - 1][4][0],
      c = rows[i][4][0];
    b.frame.quad(a, c, fold[i], fold[i - 1], zinc, P(s * 0.83, 1));
  }
  rail(
    b.roof,
    rows.map((r) => r[1][0]),
    0.155,
    0.155,
    metal,
    0.026,
  );
  if (s === 1) {
    const spine = rows[0];
    rail(
      b.roof,
      [...spine[0].slice(0, -1), ...spine[1].slice(0, -1), ...spine[2].slice(7, -1), ...spine[3]],
      0.32,
      0.29,
      zinc,
      0.05,
    );
    rail(b.roof, spine[4], 0.23, 0.18, trim, 0.04);
  }
  for (const end of [-1, 1]) {
    const edge = rows.map((r) => (end < 0 ? r[0][0] : last(r[4])));
    if (end * s > 0) edge.reverse();
    rail(b.frame, edge, 0.24, 0.22, metal);
    facade(b, edge, (p) => P(p.x, p.z - end * 0.72, p.y), 0, 6.3);
  }
}

// A sunken drain pan separates the sheets. Twin lower chords and a
// tapered triangular web carry a continuous raised ridge over the pan.
function keel(b, s) {
  const steel = b.frame;
  const base = (q) => crown(inside, q) - 0.28 * ease((Math.abs(q) - 35) / 5);
  const deck = (q) => base(q) - 0.105;
  const rise = (q) => 2.38 - 0.35 * ease((Math.abs(q) - 14) / 7) - 2.03 * ease((Math.abs(q) - 21) / 5.5);
  const top = (q) => base(q) + rise(q) - 0.09;
  const path = range(80, -40, 40);
  const sides = [inside, outside].map((p) => path.map((q) => P(s * p, q, deck(q))));
  for (let i = 1; i < path.length; i++) {
    const [a, c] = sides;
    steel.quad(a[i - 1], a[i], c[i], c[i - 1], sill, up);
    const edge = (q) => P(s * outside, q, wing(outside, q));
    steel.quad(c[i - 1], c[i], edge(path[i]), edge(path[i - 1]), zinc, P(-s, 0));
  }
  // Close the two short returns beyond the ends of the centre canopy.
  for (const e of [-1, 1]) {
    const q0 = e < 0 ? -northLip(inside) : southLip(inside);
    const r = range(6, q0, e * 40).map((q) => P(s * inside, q, deck(q)));
    skirt(steel, r, (p) => height(p, 0), sill, P(-s, 0));
    const tip = [P(s * inside, e * 40, deck(40)), P(s * outside, e * 40, wing(outside, 40))];
    skirt(b.wall, tip, (p) => height(p, 0), stone, P(0, e));
  }
  // Folded ridge flashings shelter the steel. Exposed lattices remain
  // visible on both flanks. The cap runs almost flush at the springings.
  for (const sign of [-1, 1]) {
    const rows = path.map((q) => {
      const w = 0.85 - 0.32 * ease((Math.abs(q) - 20) / 8);
      return [0.27, w].map((x, i) =>
        P(s * (16.96 + sign * x), q, base(q) + rise(q) * (i ? 0.48 : 0.995) + 0.013),
      );
    });
    skin(b.roof, rows, (i) => tone(metal, Math.floor(i / 4), sign));
    skirt(steel, rows.map(last), (p) => lift(p, -0.21), zinc, P(sign * s, 0));
  }
  const bays = range(40, -40, 40).map((q) => {
    const w = 1.1 - 0.45 * ease((Math.abs(q) - 21) / 18);
    return [
      P(s * (16.96 - w), q, deck(q) + 0.125),
      P(s * (16.96 + w), q, deck(q) + 0.125),
      P(s * 16.96, q, top(q)),
    ];
  });
  for (let j = 0; j < 3; j++)
    rail(
      steel,
      bays.map((r) => r[j]),
      j === 2 ? 0.63 : 0.27,
      j === 2 ? 0.34 : 0.27,
      j === 2 ? trim : zinc,
    );
  bays.forEach(([a, c, d], i) => {
    if (Math.abs(a.z) < 26) steel.beam(a, c, 0.27, 0.19, zinc);
    if (i && Math.abs(a.z - 1) < 26) {
      const prev = bays[i - 1];
      for (let j = 0; j < 2; j++) {
        const p = i % 2 ? prev[j] : prev[2],
          q = i % 2 ? d : bays[i][j];
        steel.beam(mix(p, q, 0.025), mix(p, q, 0.975), 0.16, 0.17, metal);
      }
    }
    if (i % 2 === 0 && Math.abs(a.z) < 26)
      for (const p of [a, c]) steel.beam(p, mix(p, d, 0.9), 0.165, 0.14, trim);
    if (i === 0 || i === 40) {
      const tip = P(d.x, i ? 43.5 : -43.95, 1.54);
      steel.beam(d, tip, 0.46, 0.45, metal);
      // Fold the cap into two tapered bearing cheeks.
      for (const foot of [a, c]) {
        const end = P(lerp(tip.x, foot.x, 0.48), tip.z, tip.y - 0.6);
        steel.quad(d, foot, end, tip, zinc, up);
        steel.tri(foot, lift(tip, -0.73), end, metal, P(foot.x - d.x, 0));
      }
      for (const x of [a, c]) steel.beam(x, lift(tip, -0.73), 0.32, 0.31, zinc);
      b.wall.beam(height(tip, 0), lift(tip, -0.18), 1.12, 1.16, stone);
    }
  });
}

function vents(b) {
  for (const q of [-12.95, 0, 12.95])
    for (const s of [-1, 1]) {
      const p = s * 5.06,
        h = crown(5.06, q);
      const ring = (w, l, y) =>
        [
          [-1, -1],
          [1, -1],
          [1, 1],
          [-1, 1],
        ].map(([i, j]) => P(p + i * w, q + j * l, h + y));
      const rings = [
        ring(1.59, 1.73, -0.63),
        ring(1.05, 1.08, 0.55),
        ring(0.86, 0.89, 0.59),
        ring(0.86, 0.89, 1.02),
        ring(1.13, 1.17, 1.08),
        ring(0.94, 0.98, 1.26),
      ];
      for (let j = 1; j < rings.length; j++) {
        const a = rings[j - 1],
          c = rings[j];
        for (let i = 0; i < 4; i++) {
          const k = (i + 1) % 4,
            out = up.clone().cross(diff(a[k], a[i]));
          b.frame.quad(a[i], a[k], c[k], c[i], [metal, zinc, shadow, sill, metal][j - 1], out);
        }
      }
      for (let i = 0; i < 4; i++)
        b.roof.tri(last(rings)[i], last(rings)[(i + 1) % 4], P(p, q + 0.18, h + 1.6), trim, up);
      for (const y of [0.72, 0.89]) {
        const outer = ring(0.98, 1.01, y),
          inner = ring(0.85, 0.88, y);
        for (let i = 0; i < 4; i++) {
          const k = (i + 1) % 4;
          b.frame.quad(outer[i], outer[k], inner[k], inner[i], zinc, up);
          skirt(
            b.frame,
            [outer[i], outer[k]],
            (p) => lift(p, -0.061),
            metal,
            up.clone().cross(diff(outer[k], outer[i])),
          );
        }
      }
    }
}

// Concrete annex or terrace. Plan loops run clockwise (south down).
function block(b, loop, h, col = stone, lip = true) {
  b.wall.polygon(loop, h, col);
  const inward = loop.map((p, i) =>
    diff(loop[(i + 1) % loop.length], p)
      .cross(up)
      .normalize(),
  );
  const inner = loop.map((p, i) => {
    const a = inward[(i + loop.length - 1) % loop.length],
      c = inward[i];
    return p.clone().addScaledVector(a.clone().add(c), 0.23 / (1 + a.dot(c)));
  });
  for (let i = 0; i < loop.length; i++) {
    const p = loop[i],
      q = loop[(i + 1) % loop.length],
      out = up.clone().cross(diff(q, p));
    b.wall.quad(p, q, height(q, h), height(p, h), cement, out);
    if (lip) {
      const u = height(p, h + 0.26),
        v = height(q, h + 0.26);
      const a = height(inner[i], u.y),
        c = height(inner[(i + 1) % loop.length], u.y);
      b.frame.quad(u, v, c, a, metal, up);
      skirt(b.frame, [u, v], (r) => height(r, h), zinc, out);
      skirt(b.frame, [a, c], (r) => height(r, h), zinc, inward[i]);
    }
  }
}
function plaza(b) {
  const arc = range(32, -1, 1).map((t) => P(16.8 * t, -46.25 + 6.12 * t * t));
  block(b, [...arc, P(15.27, -36.32), P(-15.27, -36.32)], 1.37, stone, false);
  rail(
    b.wall,
    arc.map((p) => height(p, 1.51)),
    0.38,
    0.44,
    cement,
  );
  rail(
    b.frame,
    [mix(arc[0], arc[1], 0.11), ...arc.slice(1, -1), mix(arc[32], arc[31], 0.11)].map((p) =>
      height(p, 1.75),
    ),
    0.26,
    0.14,
    zinc,
  );
  for (const s of [-1, 1])
    for (let i = 0; i < 3; i++) {
      const a = arc[16 + s * (5 + i * 3)],
        p = P(a.x, a.z + 1, 1.39);
      b.frame.beam(p, P(a.x, a.z + 3.3, 1.39), 0.18, 0.12, zinc);
    }
}

// Transform from the small hall's ridge coordinates to arena coordinates.
const delta = 0.5477 - angle,
  ca = Math.cos(delta),
  sa = Math.sin(delta);
const sub = (a, r, h = 0) => P(-26.29 + ca * a + sa * r, 88.69 - sa * a + ca * r, h);
const subDir = (a, r) => P(ca * a + sa * r, -sa * a + ca * r);
const joint = (p) => 88.69 - ((p + 26.29) * sa) / ca - 10.26 / ca;

function doors(b, a, c, lo, hi, out, n) {
  const line = (y) => [height(a, y), height(c, y)];
  skirt(b.glass, line(hi), (p) => height(p, lo), glass, out);
  for (const y of [lo, lo + 1.06, hi - 0.51, hi]) b.frame.beam(...line(y), 0.146, 0.087, zinc);
  for (const t of range(n)) {
    const p = mix(a, c, t).addScaledVector(out, 0.055);
    b.frame.beam(height(p, lo - 0.08), height(p, hi + 0.08), 0.11, 0.19, metal, diff(c, a));
  }
}
function link(b) {
  const podium = [
    P(-11.36, 35.8),
    P(20.45, 35.8),
    P(20.45, 54),
    P(14.8, 54),
    P(14.8, 57.12),
    P(15.76, 57.12),
    P(15.76, 62.21),
    P(14.8, 62.21),
    P(14.8, joint(14.8) + 1.4),
    P(-11.36, joint(-11.36) + 1.4),
  ];
  block(b, podium, 4.34, stone, false);
  // Dropped eastern eave beyond the stair landing.
  const e = (p) => 8.285 - 0.0077 * p * p;
  for (const s of [-1, 1]) {
    const rows = range(51).map((f) =>
      range(13).map((t) => {
        const q = lerp(36.35, joint(s * 11 * t) + 1.06, f);
        const p = s * t * (s < 0 ? 11.95 : 11.21 - 1.85 * ease((q - 52.6) / 1.45));
        return P(
          p,
          q,
          e(p) - (s > 0 ? 0.61 * t ** 6 * ease((q - 52) / 3) * (1 - ease((q - 64) / 2)) : 0),
        );
      }),
    );
    skin(b.roof, rows, (i, j) => tone(metal, Math.floor(i / 6), j, 0.02));
    for (let i = 1; i < 51; i++) seam(b.roof, rows[i], i % 10 === 0);
    const edge = rows.map(last);
    rail(b.frame, edge, 0.23, 0.22, zinc);
    facade(
      b,
      s < 0 ? edge.slice().reverse() : edge,
      (p) => P(p.x - s * 0.44, p.z, p.y),
      s < 0 ? 0 : 4.21,
      2.63,
    );
  }
  const ridge = [P(0.33, 36.6, 10.25), P(0.33, joint(0.33) + 0.73, 10.25)];
  b.frame.beam(...ridge, 1.01, 0.42, metal);
  for (const s of [-1, 1]) {
    const side = ridge.map((p) => P(p.x + s * 0.39, p.z, 10.125));
    skirt(b.glass, side, (p) => height(p, 8.16), glass, P(s, 0));
    for (const t of range(17)) {
      const a = mix(...side, t);
      b.frame.beam(height(a, 8.21), a, 0.13, 0.14, zinc);
    }
  }
  const curb = [
    P(0.8, 36.6, 10.29),
    P(1.81, 36.6, 8.36),
    P(1.81, joint(1.81) + 0.74, 8.36),
    P(0.8, joint(0.8) + 0.74, 10.29),
  ];
  b.roof.quad(...curb, zinc, up);
  rail(b.frame, [curb[1], curb[2]], 0.16, 0.28, metal);
  for (const t of range(16, 0.03, 0.97))
    b.frame.beam(mix(curb[0], curb[3], t), mix(curb[1], curb[2], t), 0.09, 0.11, trim);
  // Entrance doors below a shallow metal overhang. Open joints in
  // the apron are represented by narrow raised divider strips.
  doors(b, P(11.1, 41.21), P(11.1, 52.73), 4.49, 6.56, P(1, 0), 10);
  b.frame.beam(P(11.23, 40.54, 6.81), P(11.23, 52.97, 6.81), 0.85, 0.19, metal);
  for (const z of [40.8, 46.8, 52.73])
    b.frame.beam(P(11.52, z, 4.29), P(11.52, z, 6.79), 0.16, 0.18, zinc);
  for (const z of range(7, 39.9, 53.45))
    b.wall.beam(P(12.78, z, 4.35), P(20.33, z, 4.35), 0.083, 0.085, cement);
  for (const z of range(5, 55, 65)) b.wall.beam(P(14.73, z, 0), P(14.73, z, 4.58), 0.26, 0.46, stone);
  // East entrance landing and a flight of shallow exterior steps.
  for (let i = 0; i < 16; i++) {
    const x = 20.45 + i * 0.34,
      h = 4.25 - i * 0.165;
    b.wall.quad(P(x, 38, h), P(x + 0.34, 38, h), P(x + 0.34, 54, h), P(x, 54, h), stone, up);
    skirt(
      b.wall,
      [P(x + 0.34, 38, h), P(x + 0.34, 54, h)],
      (p) => height(p, i === 15 ? 0 : h - 0.165),
      cement,
      P(1, 0),
    );
    for (const z of [38, 54])
      skirt(b.wall, [P(x, z, h), P(x + 0.34, z, h)], (p) => height(p, 0), stone, P(0, z - 46));
  }
  for (const z of [38.14, 46, 53.86]) {
    b.frame.beam(P(20.45, z, 5.34), P(25.84, z, 2.73), 0.15, 0.105, zinc);
    for (let i = 0; i < 16; i += 3) {
      const p = P(20.63 + i * 0.34, z, 4.21 - i * 0.165);
      b.frame.beam(p, lift(p, 1.08), 0.075, 0.075, zinc);
    }
  }
  for (const z of [53.85, 56.9, 62.4])
    b.frame.beam(P(11.5, z, 4.51), P(14.92, z, 4.51), 0.19, 0.48, cement);
}

// Two circular arcs with offset centres form a subtle ridge. Revolve
// the section at the east spring line to make the rounded end.
function second(b) {
  const R = 13.046,
    off = 2.772,
    start = Math.asin(off / R),
    end = 1.49,
    turn = 39.07;
  const section = (a, theta, phi) => {
    const r = R * Math.sin(phi) - off,
      x = Math.cos(theta),
      z = Math.sin(theta);
    // The nose is longer along the ridge, pinched at the quarters.
    const k = 1 + 0.19 * x * x * z * z,
      dr = 0.38 * x * z * (x * x - z * z);
    const dx = x / (0.827 * k),
      dz = z / k,
      y = 0.236 * x * x;
    const p = sub(a + dx * r, dz * r, 10.57 + R * Math.cos(phi) + y * ease(r / 5));
    const radial = subDir(dx, dz).multiplyScalar(R * Math.cos(phi));
    radial.y = -R * Math.sin(phi) + (y * 6 * clamp(r / 5) * (1 - clamp(r / 5)) * R * Math.cos(phi)) / 5;
    const tangent = subDir(-z / (0.827 * k) - (dx * dr) / k, x / k - (dz * dr) / k);
    tangent.y = (-0.472 * x * z * ease(r / 5)) / Math.max(r, 0.001);
    p.normal = radial.cross(tangent).normalize().negate();
    p.sheet = [a + dx * r, dz * R * (phi - start)];
    return p;
  };
  const arc = (a, t) => range(32, start, end).map((phi) => section(a, t, phi));
  const side = range(60, 0.15, turn);
  const rim = [];
  for (const a of side.slice(1, -1)) {
    const run = [...arc(a, -Math.PI / 2).reverse(), ...arc(a, Math.PI / 2).slice(1)];
    run[32].normal = up;
    seam(b.roof, run);
  }
  for (const s of [-1, 1]) {
    const rows = side.map((a) => arc(a, (s * Math.PI) / 2));
    skin(b.roof, rows, (i, j) => tone(metal, Math.floor(i / 6), Math.floor(j / 8), 0.012));

    if (s < 0) rim.push(...rows.map(last));
    else rim.push(...rows.map(last).reverse());
  }
  const cap = range(48, -Math.PI / 2, Math.PI / 2).map((t) => arc(turn, t));
  skin(b.roof, cap, (i, j) => tone(metal, Math.floor(i / 4), Math.floor(j / 8), 0.012));
  for (let i = 0; i <= 48; i++) if (i !== 24) seam(b.roof, cap[i].slice(4), false);
  rail(b.frame, cap[24].slice(9), 0.235, 0.17, sill, 0.063, (p) => p.normal);
  rim.splice(side.length, 0, ...cap.slice(1, -1).map(last));
  // Surveyed level ledges underneath the near-vertical sheet returns.
  for (const side of [-1, 1]) {
    const ledge = [
      sub(0.24, side * 10.18, 11.68),
      sub(38.94, side * 10.18, 11.68),
      sub(38.94, side * 11.17, 11.68),
      sub(0.24, side * 11.17, 11.68),
    ];
    b.roof.quad(...ledge, metal, up);
    const outer = ledge.slice(2);
    skirt(b.frame, outer, (p) => lift(p, -0.4), zinc, subDir(0, side));
    b.frame.quad(...ledge.map((p) => lift(p, -0.4)), sill, down);
    for (const i of [0, 1])
      skirt(b.frame, [ledge[i], ledge[3 - i]], (p) => lift(p, -0.4), metal, subDir(i ? 1 : -1, 0));
  }
  const center = sub(turn, 0);
  const inset = (p) => {
    const d = diff(p, center);
    d.y = 0;
    const along = subDir(1, 0);
    d.addScaledVector(along, -Math.min(0, d.dot(along)));
    return p.clone().addScaledVector(d.normalize(), -0.71);
  };
  rail(
    b.frame,
    [mix(rim[0], rim[1], 0.37), ...rim.slice(1, -1), mix(last(rim), rim.at(-2), 0.37)],
    0.27,
    0.24,
    zinc,
  );
  facade(b, rim, inset, 0, 4.3);
  const west = [...arc(0.15, Math.PI / 2).reverse(), ...arc(0.15, -Math.PI / 2).slice(1)];
  rail(b.frame, west.slice(1, -1), 0.29, 0.31, metal, 0, () => subDir(-1, 0));
  facade(b, west, (p) => p.clone().addScaledVector(subDir(1, 0), 0.77), 0, 7.1);
  // Diagonal jambs close the west wall against the curved drum.
  for (const side of [-1, 1]) {
    const p = side < 0 ? rim[0] : last(rim),
      a = lift(inset(p), -0.68);
    const c = lift(p.clone().addScaledVector(subDir(1, 0), 0.77), -0.68);
    const out = subDir(-1, side);
    b.frame.tri(a, c, lift(p, -0.4), zinc, down);
    skirt(b.wall, [a, c], (v) => height(v, 0), stone, out);
  }
  const deck = [sub(35, -10.89), sub(57.5, -10.89), sub(57.5, 10.74), sub(35, 10.74)];
  block(b, deck, 4.392);
  // Glazed south vestibule and the structural fin at the west gable.
  const porch = [sub(19.5, 9), sub(32.1, 9), sub(32.1, 12.85), sub(19.5, 12.85)];
  block(b, porch, 3.86, metal, false);
  doors(b, sub(19.8, 13.02), sub(31.8, 13.02), 0.14, 3.72, subDir(0, 1), 8);
  b.frame.beam(sub(19.35, 12.91, 3.77), sub(32.25, 12.91, 3.77), 1.08, 0.32, metal);
  const fin = [sub(-4.08, 0, 10.3), sub(1.1, -2.1, 16.7), sub(1.1, 2.1, 16.7)];
  b.roof.tri(...fin, metal, up);
  for (const i of [1, 2]) {
    skirt(b.wall, [fin[0], fin[i]], (p) => height(p, 0), stone, subDir(-1, i === 1 ? -1 : 1));
    b.frame.beam(fin[0], fin[i], 0.34, 0.35, zinc);
  }
  b.frame.beam(sub(-4.08, 0, 10.3), sub(0.93, 0, 22.99), 0.46, 0.48, metal);
}

export function buildGym() {
  const group = new THREE.Group();
  group.name = 'Akibadai Cultural Gymnasium';
  const b = { roof: new Batch(), glass: new Batch(), wall: new Batch(), frame: new Batch() };
  for (const s of [-1, 1]) {
    wings(b, s);
    centre(b, s);
    keel(b, s);
  }
  vents(b);
  plaza(b);
  link(b);
  second(b);
  for (const [name, metalness, roughness] of [
    ['roof', 0.63, 0.42],
    ['glass', 0.16, 0.21],
    ['wall', 0, 0.78],
    ['frame', 0.35, 0.48],
  ])
    b[name].finish(
      group,
      name,
      new THREE.MeshStandardMaterial({ vertexColors: true, metalness, roughness }),
    );
  return group;
}
