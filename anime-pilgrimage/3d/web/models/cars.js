import * as THREE from 'three';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const X = (s) => V(s, 0, 0),
  Y = (s) => V(0, s, 0),
  Z = (s) => V(0, 0, s);
const signs = [-1, 1],
  pi = Math.PI;
const { sin, cos, abs, min, max } = Math;
const mix = THREE.MathUtils.lerp;
const steps = (n) => Array.from({ length: n + 1 }, (_, i) => i / n);
const mid = (a, b, t) => a.clone().lerp(b, t);
const plus = (p, v, d) => p.clone().addScaledVector(v, d);

// The first three components are linear reflectance. The last is a sample
// in the trim material's roughness/metalness lookup table.
const body = [0.7999, 0.7999, 0.7999],
  pane = [0.031, 0.046, 0.054],
  privacy = [0.0301, 0.036, 0.041];
const rubber = [0.032, 0.032, 0.033, 1],
  black = [0.031, 0.033, 0.035, 2],
  gasket = [0.0301, 0.0301, 0.0301, 3],
  plastic = [0.057, 0.061, 0.065, 2],
  steel = [0.22, 0.235, 0.25, 4],
  alloy = [0.52, 0.54, 0.55, 5],
  chrome = [0.69, 0.71, 0.73, 6],
  red = [0.51, 0.031, 0.033, 7],
  amber = [0.76, 0.225, 0.033, 7],
  lens = [0.66, 0.72, 0.75, 7],
  reflector = [0.31, 0.36, 0.4, 6],
  ivory = [0.76, 0.76, 0.72, 8],
  yellow = [0.79, 0.56, 0.045, 8];

function finishes() {
  // Discrete swatches, sampled at texel centres via uv1. Neither scale
  // nor orientation of a part affects its surface finish.
  const data = new Uint8Array(16 * 4);
  [
    [0.6, 0],
    [0.86, 0],
    [0.48, 0.04],
    [0.66, 0],
    [0.41, 0.66],
    [0.27, 0.64],
    [0.16, 0.85],
    [0.14, 0.21],
    [0.39, 0.08],
  ].forEach(([r, m], i) => data.set([255, r * 255, m * 255, 255], 4 * i));
  for (let i = 9; i < 16; i++) data.set(data.subarray(0, 4), 4 * i);
  const map = new THREE.DataTexture(data, 16, 1);
  map.name = 'Trim finishes';
  map.channel = 1;
  map.colorSpace = THREE.NoColorSpace;
  map.magFilter = THREE.LinearFilter;
  map.minFilter = THREE.LinearMipmapLinearFilter;
  map.anisotropy = 8;
  map.generateMipmaps = map.needsUpdate = true;
  const mat = (name, roughness, metalness, options) =>
    new THREE.MeshStandardMaterial({ name, vertexColors: true, roughness, metalness, ...options });
  return [
    mat('Enamel', 0.28, 0.17),
    mat('Tinted glazing', 0.05, 0.26),
    mat('Fittings', 1, 1, { roughnessMap: map, metalnessMap: map }),
  ];
}

class Batch {
  pos = [];
  col = [];
  uv = [];
  finish = [];
  idx = [];
  groups = new Map();
  vertex(p, c, u, v, group) {
    const i = this.pos.length / 3;
    this.pos.push(p.x, p.y, p.z);
    this.col.push(...c.slice(0, 3));
    this.uv.push(u, v);
    if (c.length === 4) this.finish.push((c[3] + 0.5) / 16, 0.5);
    if (group) {
      const key = group + ':' + [p.x, p.y, p.z].map((v) => Math.round(v * 1e5)).join();
      if (!this.groups.has(key)) this.groups.set(key, []);
      this.groups.get(key).push(i);
    }
    return i;
  }
  geometry() {
    const g = new THREE.BufferGeometry();
    for (const [name, a, n] of [
      ['position', this.pos, 3],
      ['color', this.col, 3],
      ['uv', this.uv, 2],
      ['uv1', this.finish, 2],
    ])
      if (a.length) g.setAttribute(name, new THREE.Float32BufferAttribute(a, n));
    g.setIndex(this.idx);
    g.computeVertexNormals();
    const normals = g.attributes.normal;
    for (const ids of this.groups.values()) {
      if (ids.length === 1) continue;
      const n = V();
      for (const i of ids) n.add(V().fromBufferAttribute(normals, i));
      n.normalize();
      for (const i of ids) normals.setXYZ(i, n.x, n.y, n.z);
    }
    g.computeBoundingBox();
    g.computeBoundingSphere();
    return g;
  }
}

function workshop(materials) {
  const batches = materials.map(() => new Batch());
  let serial = 0;
  const batch = (c) => batches[c === body ? 0 : c.length === 3 ? 1 : 2];
  function finish(name, length, width, height) {
    // Include bumpers, lights, plates and grab handles in the overall length.
    let lo = Infinity,
      hi = -Infinity;
    for (const b of batches)
      for (let i = 2; i < b.pos.length; i += 3) {
        lo = min(lo, b.pos[i]);
        hi = max(hi, b.pos[i]);
      }
    const parts = batches.map((b, i) => {
      for (let j = 2; j < b.pos.length; j += 3) b.pos[j] = ((b.pos[j] - (hi + lo) / 2) * length) / (hi - lo);
      return { geometry: b.geometry(), material: materials[i], paint: i === 0 };
    });
    return { name, length, width, height, parts };
  }
  // Grid rows follow the contour. Arc length on the surface gives metre UVs.
  function grid(c, normal, rows, group) {
    const b = batch(c),
      size = rows[0].length,
      h = rows.length;
    const v = Array(size).fill(0);
    let flip;
    for (let j = 0; j < h; j++) {
      let u = 0;
      for (let i = 0; i < size; i++) {
        const p = rows[j][i];
        if (i) u += p.distanceTo(rows[j][i - 1]);
        if (j) v[i] += p.distanceTo(rows[j - 1][i]);
        const d = b.vertex(p, c, u, v[i], group);

        if (!i || !j) continue;
        const a = d - size - 1,
          e = a + 1,
          f = d - 1;
        if (flip === undefined)
          flip =
            mid(rows[j - 1][i], p, 0.5)
              .sub(mid(rows[j - 1][i - 1], rows[j][i - 1], 0.5))
              .cross(mid(rows[j][i - 1], p, 0.5).sub(mid(rows[j - 1][i - 1], rows[j - 1][i], 0.5)))
              .dot(normal) < 0;
        if (flip) b.idx.push(a, f, e, e, f, d);
        else b.idx.push(a, e, f, e, d, f);
      }
    }
  }
  function quad(c, n, a, b, d, e) {
    grid(c, n, [
      [a, b],
      [e, d],
    ]);
  }
  function box(c, x, y, z, w, h, l) {
    const p = V(x, y, z),
      axes = [X(w / 2), Y(h / 2), Z(l / 2)];
    for (let i = 0; i < 3; i++)
      for (const s of signs) {
        const n = axes[i].clone().multiplyScalar(s);
        grid(
          c,
          n,
          signs.map((a) =>
            signs.map((b) => plus(plus(p, n, 1), axes[(i + 1) % 3], a).addScaledVector(axes[(i + 2) % 3], b)),
          ),
        );
      }
  }
  // Revolution about an arbitrary axis. Each profile entry gives axial
  // displacement, radius and finish for the following band.
  function turn(p, axis, profile, count = 16, cap = true) {
    const k = axis.clone().normalize();
    const i = V()
      .crossVectors(k, abs(k.y) < 0.9 ? Y(1) : Z(1))
      .normalize();
    const j = V().crossVectors(k, i);
    const ring = (d, r) =>
      steps(count).map((t) =>
        plus(p, k, d)
          .addScaledVector(i, r * cos(t * 2 * pi))
          .addScaledVector(j, r * sin(t * 2 * pi)),
      );
    const rings = profile.map(([d, r]) => ring(d, r));
    let group,
      arc = 0;

    for (let a = 0; a < profile.length - 1; a++) {
      const [d, r, c, sharp] = profile[a],
        [d2, r2] = profile[a + 1];

      const b = batch(c),
        step = Math.hypot(d2 - d, r2 - r);
      if (!a || sharp || c !== profile[a - 1][2]) group = 'lathe' + serial++;
      const ids = [a, a + 1].map((q, f) =>
        rings[q].map((pt, t) => b.vertex(pt, c, (t * 2 * pi * profile[q][1]) / count, arc + f * step, group)),
      );
      arc += step;
      for (let t = 0; t < count; t++) {
        const u = t + 1;
        b.idx.push(ids[0][t], ids[0][u], ids[1][t], ids[0][u], ids[1][u], ids[1][t]);
      }
    }
    if (cap)
      for (const s of signs) {
        if (s < 0 && cap === 'outer') continue;
        const q = s < 0 ? 0 : profile.length - 1,
          c = profile[q][2] || profile[q - 1][2];
        const b = batch(c),
          ids = rings[q].slice(0, -1).map((pt) => b.vertex(pt, c, pt.dot(i), pt.dot(j)));
        for (let t = 1; t < count - 1; t++) b.idx.push(ids[0], ids[s < 0 ? t + 1 : t], ids[s < 0 ? t : t + 1]);
      }
  }
  function rod(c, a, b, r, n = 6, cap = true, r2 = r) {
    turn(
      a,
      b.clone().sub(a),
      [
        [0, r, c],
        [a.distanceTo(b), r2, c],
      ],
      n,
      cap,
    );
  }
  // Rounded horizontal sections, centred on the displaced spine of the part.
  function pod(c, sections, n = 12, power = 1) {
    const bend = (v) => Math.sign(v) * abs(v) ** power;
    const rows = sections.map(([y, x, z, w, l]) =>
      steps(n).map((t) => V(x + w * bend(cos(2 * pi * t)), y, z + l * bend(sin(2 * pi * t)))),
    );
    grid(c, X(1), rows, 'pod' + serial++);
    for (const s of signs) {
      const b = batch(c),
        ids = rows[s < 0 ? 0 : rows.length - 1].slice(0, -1).map((pt) => b.vertex(pt, c, pt.x, pt.z));
      for (let t = 1; t < n - 1; t++) b.idx.push(ids[0], ids[s > 0 ? t + 1 : t], ids[s > 0 ? t : t + 1]);
    }
  }
  return { finish, grid, quad, box, turn, rod, pod };
}

// Distances along z increase from tail to nose. Belt heights at the tail,
// cabin and nose are independent of the windshield rake.
// prettier-ignore
const designs = [
 // name       L     W    H    tyre  axles        cabin foot    roof limits    belt heights       roof half-width
 ['kei',     3.40,1.48,1.75,.276,-1.09,1.12, -1.50,1.16, -1.39,.78,  1.03,1.01,.86,.598],
 ['compact', 4.04,1.72,1.49,.302,-1.26,1.29, -1.72,1.06, -1.29,.32,  1.03,.945,.75,.61],
 ['minivan', 4.70,1.76,1.84,.321,-1.44,1.45, -2.12,1.63, -1.95,.86,  1.09,1.04,.87,.707],
 ['sedan',   4.78,1.81,1.45,.327,-1.41,1.41, -1.68,1.03, -.84,.235,  .955,.928,.745,.642],
 ['suv',     4.48,1.85,1.69,.361,-1.34,1.34, -1.93,1.10, -1.485,.44, 1.12,1.07,.898,.702],
 ['keiTruck',3.40,1.48,1.80,.268,-1.02,1.04,  .37,1.51, .39,1.22,  1.04,1.03,.987,.617],
 ['van',     4.69,1.70,1.98,.321,-1.34,1.37, -2.16,1.98, -2.09,1.51, 1.11,1.09,.978,.697]
];

function wheel(shop, p, r, width, s, spec) {
  const { turn, grid } = shop,
    axis = X(s),
    h = width / 2;
  const scooter = spec === 'scooter',
    work = spec === 'van' || spec === 'keiTruck';
  const rim = scooter ? 0.67 : work ? 0.55 : spec === 'suv' ? 0.645 : 0.61;
  const n = scooter ? 28 : 20,
    depth = h + 0.002;
  const band = [
    [-h, 0.73, rubber],
    [-0.86 * h, 0.946, rubber],
    [-0.59 * h, 1, rubber],
    [0.63 * h, 1, rubber],
    [0.92 * h, 0.94, rubber],
    [h, 0.77, rubber],
    [depth, rim + 0.038, alloy, true],
    [depth + 0.007, rim, steel, true],
    [0.56 * h, rim - 0.064, black, true],
  ];
  if (scooter) band.splice(0, 3, [0, 1, rubber]);
  turn(
    p,
    axis,
    band.map(([z, a, c, k]) => [z, r * a, c, k]),
    n,
    scooter ? 'outer' : true,
  );
  const spokes = work ? 8 : spec === 'sedan' ? 10 : spec === 'kei' ? 6 : 5;
  const polar = (t, f, d) => V(p.x + s * d, p.y + r * f * cos(t), p.z + r * f * sin(t));
  for (let i = 0; i < spokes; i++) {
    const t = (2 * pi * i) / spokes,
      span = pi / spokes;
    const a = polar(t - span * 0.68, 0.16, depth),
      b = polar(t + span * 0.68, 0.16, depth);
    const half = work ? 0.59 : spec === 'suv' ? 0.39 : 0.23;
    const u = polar(t + span * half, rim, depth + 0.005),
      v = polar(t + span * 0.04 - span * half, rim, depth + 0.005);
    grid(work ? steel : alloy, axis, [
      [a, b],
      [v, u],
    ]);
    grid(steel, polar(t - pi / 2, 1, 0).sub(p), [
      [a, v],
      [plus(a, axis, -0.024), plus(v, axis, -0.024)],
    ]);
    grid(steel, polar(t + pi / 2, 1, 0).sub(p), [
      [b, u],
      [plus(b, axis, -0.024), plus(u, axis, -0.024)],
    ]);
  }
  turn(
    p,
    axis,
    [
      [0.48 * h, r * 0.21, steel],
      [depth, r * 0.205, alloy, true],
      [depth + 0.009, r * 0.162, alloy],
    ],
    10,
    'outer',
  );
  if (!scooter) {
    const bolts = work || spec === 'kei' || spec === 'compact' ? 4 : 5;
    for (let k = 0; k < bolts; k++) {
      const bolt = polar((k * 2 * pi) / bolts, 0.119, depth + 0.007);
      turn(
        bolt,
        axis,
        [
          [0, 0.011, steel],
          [0.01, 0.006, steel],
          [0.012, 0.001, steel],
        ],
        5,
        false,
      );
    }
  }
}

function automobile(design, materials) {
  const [name, length, width, height, r, rear, front, back, cowl, aft, fore, tail, belt, nose, roofW] = design;
  const shop = workshop(materials);
  const { grid, quad, box, rod, pod } = shop;
  const kei = name === 'kei',
    truck = name === 'keiTruck',
    van = name === 'van',
    suv = name === 'suv';
  const mini = name === 'minivan',
    sedan = name === 'sedan',
    compact = name === 'compact';
  const tall = kei || van || mini || truck,
    work = van || truck;
  const w = width / 2,
    L = length / 2,
    W = w - (tall ? 0.055 : 0.081),
    H = height;
  const base = suv ? 0.226 : 0.161,
    arch = r + (suv ? 0.058 : 0.037);
  const za = truck ? 0.295 : -L + 0.18,
    zb = L - 0.18;
  const axles = truck ? [front] : [rear, front];
  const split = truck ? back + 0.11 : van ? 0.68 : mini ? 0.018 : kei ? 0.015 : -0.105;
  const div = mini ? -1.01 : van ? -0.66 : kei ? -0.952 : sedan ? -0.99 : -1.075;
  const doors = [...(truck ? [] : [van ? -1.13 : rear + 0.08]), split, cowl - 0.164];
  const rearCorner = back + (truck ? 0.071 : 0.14),
    frontCorner = cowl - 0.14;
  const beltAt = (z) => belt - (tall ? 0.011 : 0.029) * z;
  function sill(z) {
    if (z < rearCorner) return mix(tail, beltAt(rearCorner), (z - za) / (rearCorner - za));
    if (z > frontCorner) return mix(beltAt(frontCorner), nose, (z - frontCorner) / (zb - frontCorner));
    return beltAt(z);
  }
  const yAt = (z) => r + Math.sqrt(max(0, arch * arch - min(...axles.map((a) => (a - z) ** 2))));
  function side(z, bottom = base) {
    const d = min(...axles.map((a) => abs(z - a))),
      swell = max(0, 1 - (d / (arch + 0.18)) ** 2);
    const top = sill(z),
      gap = top - bottom;
    const lip = Math.max(0, 1 - Math.max(0, d - arch) / 0.084);
    const corner = Math.max(0, 1 - Math.min(z - za, zb - z) / 0.285) ** 2;
    const x = w - (tall ? 0.035 : 0.068) * corner;
    // Keep the shoulder above the arch, even on the low bonnet of the sedan.
    const wrap = min(1, lip * 0.75 + 0.25 * swell);
    const shoulder = top - min(0.109, 0.255 * gap);
    return [
      [x - 0.062 + 0.058 * lip, bottom],
      [x - 0.036 + 0.036 * lip, bottom + min(0.052, 0.171 * gap)],
      [x - 0.034 + 0.028 * wrap, bottom + 0.39 * gap],
      [x - 0.022 + 0.016 * wrap, bottom + 0.622 * gap],
      [x - 0.015 + 0.015 * swell, shoulder],
      [x - 0.026 + 0.014 * swell, top - min(0.053, 0.115 * gap)],
      [W, top],
    ];
  }
  const cut = (z) => axles.some((a) => abs(z - a) < arch - 1e-7);
  const bottomAt = (z) => (cut(z) ? yAt(z) : base);
  function sideX(y, z) {
    const rows = side(z, bottomAt(z));
    let j = 1;
    while (j < rows.length - 1 && rows[j][1] < y) j++;
    const [x0, y0] = rows[j - 1],
      [x1, y1] = rows[j];
    return mix(x0, x1, THREE.MathUtils.clamp((y - y0) / (y1 - y0), 0, 1));
  }
  const stations = [
    za,
    zb,
    rearCorner,
    frontCorner,
    ...doors.flatMap((z) => [z - 0.007, z + 0.007]),
    ...(truck ? [] : [(rear + front) / 2 + 0.29]),
  ];
  for (const a of axles) {
    stations.push(a - arch - 0.095, a + arch + 0.095, a - arch + 0.003, a + arch - 0.003);
    for (const t of steps(12)) stations.push(a - arch * cos(pi * t));
  }
  const zs = stations
    .filter((z) => z >= za && z <= zb)
    .sort((a, b) => a - b)
    .filter((z, i, list) => !i || z - list[i - 1] > 0.001);
  for (const s of signs) {
    for (let i = 1; i < zs.length; i++) {
      const z0 = zs[i - 1],
        z1 = zs[i],
        z = (z0 + z1) / 2,
        wheelArch = cut(z);
      const cols = [z0, z1].map((q) => side(q, bottomAt(q)).map(([x, y]) => V(x * s, y, q)));
      const seam = doors.some((q) => abs(q - z) < 0.00701 && z1 - z0 < 0.015);
      const rows = cols[0].map((_, k) => cols.map((col) => col[k]));
      const cladding = (suv || van) && (!wheelArch || suv);
      grid(cladding ? black : seam ? gasket : body, X(s), rows.slice(0, 2), 'sill');
      grid(seam ? gasket : body, X(s), rows.slice(1, 3), 'side');
      grid(seam ? gasket : body, X(s), rows.slice(2, 5), 'side');
      grid(seam ? gasket : body, X(s), rows.slice(4), 'shoulder');
      const edge = rows[0];
      if (wheelArch) {
        const a = axles.find((a) => abs(a - z) < arch);
        grid(gasket, V(0, -1, a - z), [edge, edge.map((p) => plus(p, X(-s), 0.265))]);
      } else {
        grid(black, Y(-1), [edge, edge.map((p) => V(s * (w - 0.32), base + 0.036, p.z))]);
      }
    }
    for (const a of axles) {
      const points = steps(12).map((t) => V(s * (w - 0.25), r + arch * sin(t * pi), a - arch * cos(t * pi)));
      grid(black, X(s), [points, points.map((p) => V(p.x, base, p.z))]);
    }
  }
  box(black, 0, base + 0.082, (za + zb) / 2, width - 0.57, 0.1, zb - za);
  for (const a of [rear, front])
    for (const s of signs) {
      const tyreWidth = r * (work ? 0.546 : 0.642);
      wheel(shop, V(s * (w - tyreWidth / 2 - 0.022), r, a), r, tyreWidth, s, name);
    }

  // A continuous plan-view radius rounds the two bumper corners. Reuse the
  // same surface for the deck boundary and the lamp / intake surrounds.
  const across = [0, 0.38, 0.74, 0.85, 0.895, 0.919, 0.966, 1];
  function endPoint(d, s, u, x, y) {
    const arc = max(0, (u - 0.74) / 0.26),
      bow = Math.sqrt(max(0, 1 - arc * arc));
    const lip = 0.023 * Math.exp(-(((y - 0.378) / 0.085) ** 2));
    const extension = (d < 0 && truck ? 0.071 : 0.138) + lip - 0.039 * u * u - 0.067 * max(0, (0.29 - y) / 0.14);
    return V(s * x * u, y, (d < 0 ? za : zb) + d * bow * extension);
  }
  function fascia(d, s, u, y, offset = 0) {
    const z = d < 0 ? za : zb;
    const p = endPoint(d, s, u, sideX(y, z), y);
    return p.addScaledVector(V(s * u ** 5, 0, d * (1 - u ** 6)).normalize(), offset);
  }
  for (const d of signs)
    for (const s of signs) {
      const z = d < 0 ? za : zb,
        rows = side(z).map(([x, y]) => across.map((u) => endPoint(d, s, u, x, y)));
      grid(truck && d < 0 ? black : body, Z(d), rows.slice(0, 2), 'valance' + d);
      grid(body, Z(d), rows.slice(1, 5), 'bumper' + d);
      grid(body, Z(d), rows.slice(4), 'bonnet' + d);
      const bottom = rows[0];
      grid(black, Y(-1), [bottom, bottom.map((p) => V(p.x * 0.93, p.y + 0.033, z - d * 0.054))]);
    }

  // Loft cabin from the waist up through the glass and roof cant rails.
  // t=1 is the tangent at the top of the windows.
  const endZ = (d, t) => (d > 0 ? mix(cowl, fore, t) : mix(back, aft, t));
  const cw = (t) => mix(W, roofW, t) + 0.021 * sin(pi * t);
  const top = H - (tall ? 0.096 : 0.108);
  const cabY = (z, t) => mix(beltAt(z), top, t) + 0.008 * sin(pi * t);
  const radius = (d, t) => (d < 0 && truck ? 0.071 : mix(0.14, 0.115, t));
  function screen(d, s, u, t) {
    const dz = radius(d, t),
      z =
        endZ(d, t) +
        d *
          (dz * (Math.sqrt(max(0, 1 - max(0, (u - 0.74) / 0.26) ** 2)) - 1) +
            (0.068 - 0.029 * t) * (1 - u * u) +
            0.025 * sin(pi * t) * (1 - u ** 4));
    return V(s * cw(t) * u, cabY(z, t), z);
  }
  const edgeZ = (d, t) => screen(d, 1, 1, t).z;
  const pillarZ = (j, t) => {
    if (j === 0) return edgeZ(-1, t);
    if (j === 3) return edgeZ(1, t);
    if (j === 1) return mix(div, mix(edgeZ(-1, 1), split - 0.09, sedan ? 0.23 : 0.37), t);
    return mix(split, split - (van ? -0.035 : truck ? -0.015 : 0.103), t);
  };
  const levels = [0, 0.047, 0.081, 0.52, 0.903, 0.932, 1];
  for (const s of signs) {
    for (const d of signs) {
      const z = d > 0 ? zb : za;
      const outer = across.map((u) => fascia(d, s, u, sill(z)));
      const inner = across.map((u) => screen(d, s, u, 0));
      const deck = steps(tall ? 2 : 4).map((t) =>
        outer.map((p, i) => {
          const q = mid(p, inner[i], t);
          const u = across[i];
          const crown = (tall ? 0.025 : 0.048) * (1 - u * u) + (u === 0.74 ? 0.014 : 0);
          q.y = mix(p.y, inner[i].y, t) + sin(t * pi) * crown;
          return q;
        }),
      );
      deck[0] = outer;
      deck[deck.length - 1] = inner;
      if ((d > 0 && !work) || (d < 0 && sedan)) {
        const inside = deck.map((row) => row.slice(0, 3));
        const outside = deck.map((row) => [mid(row[2], row[3], 0.11), ...row.slice(3)]);
        grid(body, Y(1), inside, 'deck' + d);
        grid(
          gasket,
          Y(1),
          deck.map((row, i) => [row[2], outside[i][0]]),
        );
        grid(body, Y(1), outside, 'fender' + d);
      } else grid(body, Y(1), deck, 'deck' + d);
      const panes = across;
      const rows = levels.map((t) => panes.map((u) => screen(d, s, u, t)));
      for (let k = 0; k < levels.length - 1; k++) {
        const border = k === 0 || k === 5,
          trim = k === 1 || k === 4;
        const pair = rows.slice(k, k + 2);
        const tint = d > 0 || truck ? pane : privacy;
        grid(
          border ? body : trim ? gasket : tint,
          Z(d),
          pair.map((a) => a.slice(0, 5)),
          'screen' + d,
        );
        grid(
          border ? body : gasket,
          Z(d),
          pair.map((a) => a.slice(4, 6)),
          'screen' + d,
        );
        grid(
          body,
          V(s, 0, d),
          pair.map((a) => a.slice(5)),
          'pillar' + d,
        );
      }
    }
    // Window dividers follow the rake of the pillars. Each opening includes
    // a rubber reveal, with a wider painted blind quarter on the cargo van.
    for (let j = truck ? 2 : 0; j < 3; j++) {
      const blank = van && j !== 2;
      const rows = levels.map((t) => {
        const lo = truck ? edgeZ(-1, t) : pillarZ(j, t),
          hi = pillarZ(j + 1, t);
        const a = lo + (j === 0 || truck ? min(0.21 * (hi - lo), 0.057 + (sedan ? 0.112 : 0.045) * t) : 0.047);
        const b = hi - (j === 2 ? 0.054 + 0.036 * (1 - t) ** 5 : 0.046);
        const values = blank ? [lo, hi] : [lo, a, a + 0.015, b - 0.015, b, hi];
        return values.map((z) => V(s * cw(t), cabY(z, t), z));
      });
      for (let k = 0; k < levels.length - 1; k++) {
        const pair = rows.slice(k, k + 2);
        if (blank || k === 0 || k === 5) grid(body, X(s), pair, 'doors');
        else {
          const segment = (c, i, e) =>
            grid(
              c,
              X(s),
              pair.map((a) => a.slice(i, e)),
              'doors',
            );
          segment(j === 0 || truck || van ? body : black, 0, 2);
          segment(j === 2 ? body : black, 4, 6);
          segment(gasket, 1, 3);
          segment(gasket, 3, 5);
          segment(
            k === 1 && (suv || sedan || mini) ? steel : k === 1 || k === 4 ? gasket : j === 2 ? pane : privacy,
            2,
            4,
          );
        }
      }
    }
  }
  // Roll the eaves inward before spanning the shallow crown.
  function roofPoint(d, s, u, t) {
    const p = screen(d, s, u, 1),
      q = sin((t * pi) / 2);
    p.x -= s * 0.117 * u * (1 - cos((t * pi) / 2));
    p.z -= d * 0.142 * (1 - cos((t * pi) / 2));
    p.y += q * (H - top - 0.024 * u * u - 0.019);
    return p;
  }
  for (const s of signs) {
    for (const d of signs) {
      grid(
        body,
        Z(d),
        steps(4).map((t) => across.map((u) => roofPoint(d, s, u, t))),
        'roof',
      );
    }
    grid(
      body,
      X(s),
      steps(4).map((t) => signs.map((d) => roofPoint(d, s, 1, t))),
      'roof',
    );
    const roof = (u, t) => {
      const p = mid(roofPoint(-1, s, u, 1), roofPoint(1, s, u, 1), t);
      p.y += 0.019 * (1 - u * u) * sin(pi * t);
      return p;
    };
    const line = steps(6);
    const crown = line.map((t) => across.map((u) => roof(u, t)));
    grid(
      body,
      Y(1),
      crown.map((row) => row.slice(0, 5)),
      'roof',
    );
    grid(
      tall || suv ? plastic : body,
      Y(1),
      crown.map((row) => row.slice(4, 6)),
    );
    grid(
      body,
      Y(1),
      crown.map((row) => row.slice(5)),
      'roof',
    );
    if (van || mini || kei) {
      for (const u of van ? [0.16, 0.42, 0.68] : [0.27, 0.63]) {
        const section = line.map((t) => {
          const p = roof(u, mix(0.049, 0.951, t));
          const k = t === 0 || t === 1 ? 0.13 : 1;
          return [
            V(p.x - 0.033, p.y - 0.006, p.z),
            V(p.x - 0.017 * k, p.y + 0.011 * k, p.z),
            V(p.x + 0.017 * k, p.y + 0.011 * k, p.z),
            V(p.x + 0.033, p.y - 0.006, p.z),
          ];
        });
        grid(body, Y(1), section);
      }
    }
  }

  // Return the edges of each insert into the underlying fascia. Centre
  // inserts continue through x=0 so there is no centre seam or internal cap.
  function insert(d, s, c, us, bounds, offset = 0.033, wall = black) {
    const rows = [0, 1].map((k) => us.map((u) => fascia(d, s, u, bounds(u)[k], offset)));
    grid(c, Z(d), rows, 'inset' + d + offset);
    const foot = rows.map((row) => row.map((p, i) => fascia(d, s, us[i], p.y, -0.012)));
    for (let k = 0; k < 2; k++) {
      grid(wall, Y(k ? 1 : -1), [rows[k], foot[k]]);
      const q = k ? us.length - 1 : 0;
      if (us[q]) grid(wall, X(s * (k ? 1 : -1)), [rows.map((row) => row[q]), foot.map((row) => row[q])]);
    }
  }
  for (const s of signs)
    for (const d of signs) {
      if (d < 0 && truck) continue;
      const f = d > 0,
        y = sill(f ? zb : za);
      const cluster = f
        ? kei
          ? 0.37
          : mini
            ? 0.542
            : truck
              ? 0.405
              : suv
                ? 0.572
                : compact
                  ? 0.43
                  : 0.49
        : tall
          ? 0.64
          : sedan
            ? 0.32
            : suv
              ? 0.31
              : 0.436;
      const depth = f ? (kei ? 0.186 : work ? 0.194 : mini ? 0.144 : suv ? 0.113 : 0.102) : tall ? 0.184 : 0.133;
      const edge = (u) => {
        const t = (u - cluster) / (1 - cluster);
        const hi = y - (compact ? 0.151 : 0.105) + (f && !tall ? (compact ? 0.118 : 0.067) : 0.037) * t;
        return [hi - depth * (0.69 + 0.44 * sin(pi * t) - (tall ? -0.24 : 0.32) * t ** 5), hi];
      };
      const us = [cluster, mix(cluster, 0.74, 0.57), 0.74, 0.85, 0.933, 0.98];
      // Form the bezel and lens as adjacent bands.
      const rimRows = [0, 1].map((v) => us.map((u) => fascia(d, s, u, edge(u)[v], 0.035)));
      const lightRows = [0.085, 0.42, 0.85, 0.932].map((v) =>
        us.map((u, i) => {
          const x = i === 0 ? u + 0.021 : i === us.length - 1 ? u - 0.026 : u;
          const [lo, hi] = edge(x);
          return fascia(d, s, x, mix(lo, hi, v), 0.043 + 0.007 * sin(pi * v));
        }),
      );
      for (const k of [0, 1]) {
        const inset = us.map((u) => fascia(d, s, u, edge(u)[k], -0.01));
        grid(black, Y(k ? 1 : -1), [inset, rimRows[k]]);
        grid(black, Z(d), [rimRows[k], lightRows[k * 3]]);
        const i = k ? us.length - 1 : 0;
        const ends = rimRows.map((row, v) => fascia(d, s, us[i], edge(us[i])[v], -0.01));
        grid(black, X(k ? s : -s), [ends, rimRows.map((row) => row[i])]);
        grid(black, k ? V(s, 0, d * 0.3) : Z(d), [
          [0, 0.396, 0.903, 1].map((t) => mid(rimRows[0][i], rimRows[1][i], t)),
          lightRows.map((row) => row[i]),
        ]);
      }
      for (let j = 0; j < 3; j++)
        for (let i = 0; i < us.length - 1; i++) {
          const color = f
            ? j === 2
              ? lens
              : i === 4 && j === 1
                ? amber
                : j === 0
                  ? reflector
                  : i === 1 || i === 3
                    ? lens
                    : chrome
            : j === 1 && i < 2
              ? lens
              : j === 2 && i === 3
                ? amber
                : red;
          grid(
            color,
            Z(d),
            lightRows.slice(j, j + 2).map((a) => a.slice(i, i + 2)),
            'lamp' + d,
          );
        }
      if (f) {
        const upper = y - (compact ? 0.149 : 0.106),
          lower = upper - depth * (suv ? 1.81 : mini ? 1.55 : 0.85);
        const n = mini ? 4 : kei || van ? 2 : 1;
        insert(1, s, gasket, [0, 0.235, cluster - 0.023], (u) => [lower + 0.022 * u, upper - 0.028 * u * u]);
        for (let j = 0; j < n; j++) {
          const h = mix(lower + 0.009, upper - 0.011, (j + 0.64) / n);
          const path = [0, 0.235, cluster - 0.026].map((u) => fascia(1, s, u, h - 0.025 * u * u, 0.051));
          grid(j === n - 1 ? chrome : steel, Z(1), [
            path,
            path.map((p) => plus(p, V(0, -1, -0.52), mini ? 0.012 : 0.009)),
          ]);
        }
        const hi = min(0.451, lower - 0.028);
        insert(1, s, black, [0, 0.24, 0.47, 0.614], (u) => [base + 0.054 + 0.042 * u * u, hi - 0.056 * u * u]);
        for (const u of [0.31, 0.41, 0.51]) {
          const p = fascia(1, s, u, base + 0.079, 0.044);
          rod(plastic, p, plus(p, Y(1), hi - base - 0.116), 0.008, 4, false);
        }
        if (!truck) {
          insert(1, s, plastic, [0.707, 0.82, 0.906], (u) => [
            base + 0.075 + 0.06 * (u - 0.7),
            hi - 0.018 + 0.16 * (u - 0.7),
          ]);
          const p = fascia(1, s, 0.807, (base + 0.075 + hi) / 2, 0.041);
          rod(lens, p, plus(p, Z(1), 0.018), 0.035, 10);
        }
      } else {
        insert(-1, s, black, [0, 0.45, 0.74, 0.9], (u) => [base + 0.031, base + 0.117 - 0.029 * u * u]);
        insert(-1, s, red, [0.674, 0.78, 0.865], (u) => [0.348 + 0.066 * (u - 0.67), 0.38 + 0.076 * (u - 0.67)]);
        // Hatch reveal and garnish below the glass.
        const rail = [0, 0.5 * cluster, cluster - 0.02].map((u) => fascia(-1, s, u, y - 0.145, 0.032));
        grid(work ? black : chrome, Z(-1), [rail, rail.map((p) => plus(p, Y(-1), 0.019))]);
        const seam = [0.408, 0.52, y - depth - 0.133].map((h) => fascia(-1, s, cluster - 0.032, h, 0.008));
        for (let k = 1; k < seam.length; k++) rod(gasket, seam[k - 1], seam[k], 0.007, 4, false);
        rod(gasket, seam[0], fascia(-1, s, 0, 0.407, 0.011), 0.007, 4, false);
        if (tall) {
          const p = (u, t) => screen(-1, s, u, t).add(V(s * 0.016, 0, -0.036));
          const levels = [0.014, 0.176, 0.238, mini ? 0.82 : kei ? 0.685 : 0.551];
          for (let i = 0; i < 3; i++) {
            grid(
              i === 1 ? lens : red,
              Z(-1),
              levels.slice(i, i + 2).map((t) => [0.899, 0.94, 0.98].map((u) => p(u, t))),
            );
          }
          for (const u of [0.899, 0.98])
            grid(
              black,
              X(s * (u > 0.94 ? 1 : -1)),
              levels.map((t) => [screen(-1, s, u, t), p(u, t)]),
            );
          for (const t of [levels[0], levels[3]])
            grid(
              black,
              Y(t === levels[0] ? -1 : 1),
              [0.899, 0.94, 0.98].map((u) => [screen(-1, s, u, t), p(u, t)]),
            );
        }
      }
      const plateY = f ? 0.361 : work ? 0.579 : 0.592;
      if (s > 0) {
        // Bevelled frame. The plate itself fills the opening.
        const frame = (w, h, z) =>
          [
            [-1, -1],
            [1, -1],
            [1, 1],
            [-1, 1],
            [-1, -1],
          ].map(([x, y]) => V(w * x, plateY + h * y, d * (L + z)));
        const lip = f ? 0.033 : 0.005;
        const outer = frame(0.181, 0.096, lip),
          face = frame(0.1665, 0.0825, lip + 0.003);
        const foot = frame(0.187, 0.102, lip - 0.073);
        for (let i = 0; i < 4; i++) {
          const n = [Y(-1), X(1), Y(1), X(-1)][i];
          grid(
            black,
            n,
            [foot, outer].map((row) => row.slice(i, i + 2)),
          );
          grid(
            black,
            Z(d),
            [outer, face].map((row) => row.slice(i, i + 2)),
          );
        }
        quad(kei || truck ? yellow : ivory, Z(d), ...face.slice(0, 4));
      }
    }
  for (const s of signs) {
    const post = screen(1, s, 1, 0.116),
      x = s * (w + 0.083);
    const y = post.y + 0.046,
      z = post.z - (work ? 0.026 : 0.081);
    rod(black, post, V(x, y - 0.04, z), 0.032, 6, true, 0.024);
    pod(
      black,
      [
        [y - 0.066, x, z, 0.075, 0.044],
        [y - 0.041, x, z, 0.112, 0.07],
        [y + 0.028, x, z, 0.111, 0.062],
        [y + 0.043, x, z, 0.084, 0.048],
      ],
      10,
      0.72,
    );
    pod(
      work ? plastic : body,
      [
        [y - 0.032, x, z + 0.031, 0.115, 0.058],
        [y + 0.024, x, z + 0.035, 0.111, 0.064],
        [y + 0.076, x, z + 0.018, 0.084, 0.044],
      ],
      10,
      0.75,
    );
    const a = V(x - s * 0.081, y - 0.038, z - 0.073),
      b = V(x + s * 0.089, y - 0.038, z - 0.064);
    quad(reflector, Z(-1), a, b, plus(b, Y(1), 0.075), plus(a, Y(1), 0.084));
    for (const q of truck ? [cowl - 0.819] : [split + 0.146, van ? split - 0.18 : rear + 0.28]) {
      const h = sill(q) - 0.116,
        u = s * (sideX(h, q) + 0.011);
      rod(work ? black : alloy, V(u, h, q - 0.074), V(u, h + 0.005, q + 0.072), 0.017, 6, true, 0.013);
    }
    // Right hand drive. The parked blades sweep to the same side.
    const blade = (x, t) => {
      const p = screen(1, Math.sign(x), abs(x), t);
      return p.add(V(0, 0.016, 0.026));
    };
    const left = s === 1 ? -0.043 : -0.85,
      right = s === 1 ? 0.802 : -0.095;
    const a0 = blade(left, 0.149),
      b0 = blade(right, 0.108),
      m = blade((left + right) / 2, 0.137);
    rod(black, a0, m, 0.009, 4, false);
    rod(black, m, b0, 0.009, 4, false);
    rod(black, blade(right - 0.04, 0.021), m, 0.011, 5, false);
    if (suv || mini) {
      const a = V(s * (roofW - 0.106), H - 0.048, aft + 0.24),
        b = V(a.x, a.y, fore - 0.192);
      const p = plus(a, V(0, 1, 1), 0.099),
        q = plus(b, V(0, 1, -1), 0.099);
      rod(black, a, p, 0.033, 6, true, 0.022);
      rod(alloy, p, q, 0.023, 8);
      rod(black, q, b, 0.023, 6, true, 0.033);
    }
    if (van || mini) {
      const h = belt - 0.067,
        x = s * (w - 0.005);
      rod(black, V(x, h + 0.024, za + 0.27), V(x, h, div + 0.29), 0.013, 5);
    }
  }
  if (!truck && !sedan) {
    const p0 = screen(-1, 1, 0, 0.972);
    box(red, 0, p0.y, p0.z - 0.013, 0.323, 0.03, 0.038);
    const blade = (u) => plus(screen(-1, 1, u, 0.139), Z(-1), 0.032);
    rod(black, blade(0), blade(0.753), 0.012, 5);
    rod(black, screen(-1, 1, 0.051, 0.023), blade(0.431), 0.017, 5);
    const p = V(0, H - 0.022, aft + 0.31);
    if (!van) rod(black, p, plus(p, V(0, 1, -1.4), kei ? 0.137 : 0.081), 0.022, 7, true, 0.007);
  }
  if (truck) {
    // Pressed drop sides, exposed chassis, corrugated deck and cab guard.
    const cz = -0.733;
    box(black, 0, 0.284, cz, 1.02, 0.194, 1.706);
    const sheet = [[-0.727, 0.698]];
    for (let i = -5; i <= 5; i++)
      for (const [x, y] of [
        [-0.041, 0.698],
        [-0.022, 0.717],
        [0.022, 0.717],
        [0.041, 0.698],
      ])
        sheet.push([i * 0.113 + x, y]);
    sheet.push([0.727, 0.698]);
    const floor = signs.map((d) => sheet.map(([x, y]) => V(x, y, cz + d * 0.945)));
    for (let i = 1; i < sheet.length; i++)
      grid(
        body,
        Y(1),
        floor.map((row) => row.slice(i - 1, i + 1)),
      );
    for (const s of signs) {
      const row = floor[s > 0 ? 1 : 0];
      grid(body, Z(s), [row, row.map((p) => V(p.x, 0.606, p.z))]);
      grid(
        body,
        X(s),
        signs.map((d) => [0.606, 0.698].map((y) => V(s * 0.727, y, cz + d * 0.945))),
      );
    }
    quad(
      black,
      Y(-1),
      V(-0.727, 0.606, cz - 0.945),
      V(0.727, 0.606, cz - 0.945),
      V(0.727, 0.606, cz + 0.945),
      V(-0.727, 0.606, cz + 0.945),
    );
    for (const s of signs) {
      box(body, s * 0.716, 0.855, cz, 0.048, 0.314, 1.89);
      box(body, s * 0.713, 1.03, cz, 0.049, 0.036, 1.89);
      for (const z of [-1.56, -0.804, 0.098]) {
        rod(steel, V(s * 0.746, 0.752, z - 0.068), V(s * 0.746, 0.752, z + 0.068), 0.021, 6);
        box(alloy, s * 0.753, 0.805, z, 0.04, 0.074, 0.052);
      }
      box(black, s * 0.593, 0.428, -1.365, 0.214, 0.311, 0.045);
      box(plastic, s * 0.611, 0.453, -0.665, 0.215, 0.269, 0.051);
      box(steel, s * 0.56, 0.428, -0.229, 0.242, 0.294, 0.5);
      box(black, s * 0.698, 0.427, -0.234, 0.036, 0.054, 0.386);
      rod(body, V(s * 0.636, 0.682, 0.25), V(s * 0.636, 1.722, 0.25), 0.03, 6);
      box(black, s * 0.497, 0.477, -1.606, 0.39, 0.219, 0.094);
      box(red, s * 0.439, 0.478, -1.676, 0.195, 0.129, 0.046);
      box(amber, s * 0.604, 0.478, -1.676, 0.099, 0.129, 0.046);
      box(black, s * 0.408, 0.313, -1.477, 0.083, 0.075, 0.284);
    }
    for (const y of [1.051, 1.282, 1.672]) rod(body, V(-0.64, y, 0.25), V(0.64, y, 0.25), 0.019, 6);
    box(body, 0, 0.874, -1.663, 1.376, 0.314, 0.06);
    box(body, 0, 0.876, 0.197, 1.376, 0.318, 0.047);
    box(black, 0, 0.434, -1.585, 0.424, 0.263, 0.14);
    box(yellow, 0, 0.456, -1.677, 0.334, 0.168, 0.044);
  }
  return shop.finish(name, length, width, height);
}

function scooterModel(materials) {
  const shop = workshop(materials);
  const { grid, box, rod, pod, turn } = shop;
  const r = 0.227,
    front = 0.619,
    rear = -0.581;
  // Step-through frame, floor tray and the apron in front of the rider.
  const shell = (c, rows, n = 16, e = 0.72) =>
    pod(
      c,
      rows.map(([y, z, w, l]) => [y, 0, z, w, l]),
      n,
      e,
    );
  shell(
    black,
    [
      [0.126, 0.007, 0.143, 0.26],
      [0.17, 0.004, 0.184, 0.339],
      [0.197, 0.014, 0.194, 0.359],
    ],
    16,
    0.5,
  );
  shell(
    body,
    [
      [0.174, 0.018, 0.182, 0.34],
      [0.207, 0.021, 0.218, 0.36],
      [0.229, 0.04, 0.212, 0.338],
    ],
    16,
    0.53,
  );
  shell(
    rubber,
    [
      [0.222, 0.066, 0.207, 0.298],
      [0.264, 0.066, 0.191, 0.285],
    ],
    16,
    0.51,
  );
  shell(
    plastic,
    [
      [0.301, 0.351, 0.164, 0.079],
      [0.45, 0.412, 0.206, 0.108],
      [0.744, 0.435, 0.214, 0.108],
      [0.829, 0.453, 0.154, 0.081],
    ],
    14,
    0.66,
  );
  shell(
    body,
    [
      [0.257, 0.326, 0.163, 0.101],
      [0.352, 0.405, 0.223, 0.125],
      [0.552, 0.49, 0.251, 0.149],
      [0.687, 0.496, 0.249, 0.171],
      [0.804, 0.475, 0.194, 0.135],
      [0.864, 0.464, 0.123, 0.09],
    ],
    16,
    0.71,
  );
  shell(
    black,
    [
      [0.31, -0.408, 0.129, 0.284],
      [0.413, -0.467, 0.164, 0.354],
      [0.587, -0.448, 0.219, 0.365],
    ],
    16,
  );
  shell(
    body,
    [
      [0.269, -0.222, 0.126, 0.093],
      [0.34, -0.322, 0.183, 0.247],
      [0.479, -0.442, 0.233, 0.344],
      [0.587, -0.435, 0.251, 0.406],
      [0.659, -0.432, 0.242, 0.409],
      [0.702, -0.439, 0.193, 0.348],
    ],
    20,
  );
  // A scooped saddle with a raised pillion and welt.
  shell(
    black,
    [
      [0.646, -0.43, 0.201, 0.338],
      [0.7, -0.407, 0.231, 0.386],
      [0.738, -0.407, 0.222, 0.376],
    ],
    20,
  );
  shell(
    rubber,
    [
      [0.726, -0.402, 0.221, 0.372],
      [0.768, -0.408, 0.207, 0.357],
      [0.782, -0.405, 0.174, 0.339],
    ],
    20,
  );
  shell(
    black,
    [
      [0.761, -0.593, 0.195, 0.178],
      [0.807, -0.593, 0.189, 0.179],
      [0.827, -0.594, 0.153, 0.153],
    ],
    16,
    0.66,
  );
  for (const z of [rear, front])
    for (const s of signs) wheel(shop, V(0, r, z), r, z < 0 ? 0.117 : 0.098, s, 'scooter');
  for (const s of signs) {
    const axle = V(s * 0.075, r, front),
      fork = V(s * 0.081, 0.508, 0.548);
    rod(alloy, axle, fork, 0.026, 10);
    rod(steel, fork, V(s * 0.07, 0.689, 0.472), 0.019, 8);
    rod(steel, V(s * 0.058, r, front), V(s * 0.106, r, front), 0.037, 10);
    rod(steel, V(s * 0.074, r, rear), V(s * 0.126, 0.274, -0.218), 0.039, 8);
    const spring = V(s * 0.124, r, rear);
    rod(steel, spring, V(s * 0.153, 0.558, -0.511), 0.023, 8);
    for (let k = 0; k < 6; k++) {
      const p = plus(spring, V(0.003 * s, 0.023, 0.004), k + 2);
      rod(black, p, plus(p, Y(1), 0.012), 0.032, 7, false);
    }
    rod(chrome, V(s * 0.187, 0.654, -0.591), V(s * 0.209, 0.717, -0.805), 0.013, 7);
    rod(chrome, V(s * 0.209, 0.717, -0.805), V(s * 0.128, 0.72, -0.867), 0.013, 7);
    // Centre stand bearing against the pavement.
    rod(black, V(s * 0.118, 0.182, -0.247), V(s * 0.148, 0.018, -0.338), 0.016, 7);
    rod(black, V(s * 0.146, 0.013, -0.344), V(s * 0.146, 0.013, -0.281), 0.013, 6);
    for (let i = 0; i < 3; i++) {
      const x = s * (0.096 + i * 0.03);
      rod(plastic, V(x, 0.263, -0.08), V(x, 0.263, 0.255), 0.005, 5, false);
    }
    const grip = V(s * 0.238, 0.959, 0.399),
      outer = V(s * 0.365, 0.949, 0.354);
    rod(steel, V(0, 0.966, 0.451), grip, 0.02, 7);
    rod(rubber, grip, outer, 0.025, 10);
    rod(alloy, V(s * 0.211, 0.952, 0.416), V(s * 0.34, 0.941, 0.432), 0.008, 6);
    rod(black, V(s * 0.19, 0.953, 0.442), V(s * 0.256, 1.121, 0.468), 0.009, 6);
    const mx = s * 0.304;
    pod(
      black,
      [
        [1.077, mx, 0.47, 0.042, 0.024],
        [1.121, mx, 0.472, 0.073, 0.038],
        [1.166, mx, 0.47, 0.043, 0.022],
      ],
      12,
    );
    rod(reflector, V(mx, 1.121, 0.46), V(mx, 1.121, 0.428), 0.043, 12);
    rod(amber, V(s * 0.173, 0.961, 0.488), V(s * 0.173, 0.961, 0.546), 0.032, 10);
    rod(amber, V(s * 0.151, 0.59, -0.751), V(s * 0.151, 0.59, -0.837), 0.033, 10);
  }
  rod(chrome, V(-0.128, 0.72, -0.867), V(0.128, 0.72, -0.867), 0.013, 7);
  rod(steel, V(0.144, 0.193, -0.269), V(0.174, 0.274, -0.774), 0.067, 14);
  rod(black, V(0.174, 0.274, -0.75), V(0.174, 0.282, -0.801), 0.04, 10);
  rod(alloy, V(0.202, 0.228, -0.388), V(0.218, 0.288, -0.698), 0.036, 10);
  pod(
    plastic,
    [
      [0.138, -0.124, -0.462, 0.045, 0.224],
      [0.246, -0.131, -0.427, 0.067, 0.276],
      [0.312, -0.126, -0.438, 0.044, 0.219],
    ],
    12,
    0.59,
  );
  shell(
    body,
    [
      [0.873, 0.446, 0.11, 0.087],
      [0.942, 0.459, 0.205, 0.12],
      [1.012, 0.45, 0.177, 0.111],
      [1.054, 0.45, 0.104, 0.087],
    ],
    16,
  );
  turn(
    V(0, 0.968, 0.522),
    V(0, 0.14, 1),
    [
      [0, 0.086, black],
      [0.043, 0.084, chrome, true],
      [0.06, 0.077, lens, true],
      [0.081, 0.043, lens],
    ],
    18,
  );
  rod(privacy, V(0, 1.02, 0.404), V(0, 1.047, 0.379), 0.058, 14);
  shell(
    red,
    [
      [0.524, -0.772, 0.076, 0.039],
      [0.588, -0.811, 0.128, 0.051],
      [0.641, -0.811, 0.12, 0.048],
    ],
    12,
  );
  box(black, 0, 0.434, -0.787, 0.186, 0.245, 0.045);
  box(ivory, 0, 0.448, -0.828, 0.165, 0.103, 0.037);
  for (const z of [rear, front]) {
    const rows = steps(12).map((t) => {
      const a = mix(-1.25, z < 0 ? 1.22 : 0.855, t);
      return [-1, -0.79, 0, 0.79, 1].map((k) => {
        const d = (z < 0 ? 0.282 : 0.267) - k * k * 0.027;
        return V(k * 0.081, r + cos(a) * d, z + sin(a) * d);
      });
    });
    grid(z < 0 ? black : body, V(0, 1, -1), rows);
  }
  return shop.finish('scooter', 1.72, 0.754, 1.166);
}

export function buildCars() {
  const materials = finishes();
  return [...designs.map((d) => automobile(d, materials)), scooterModel(materials)];
}
