import * as THREE from 'three';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const up = V(0, 1, 0),
  tau = Math.PI * 2;
const { sin, cos, sqrt, abs, min, max, floor, round } = Math;
const clamp = (x, a = 0, b = 1) => min(b, max(a, x));
const radial = (a, r = 1, h = 0) => V(cos(a) * r, h, sin(a) * r);
const offset = (p, d, k) => p.clone().addScaledVector(d, k);
const blend = (a, b, t) => a.clone().lerp(b, t);
function random(seed) {
  return (a = 0, b = 1) => {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return a + ((b - a) * seed) / 4294967296;
  };
}

function texture(name, data, w, h, repeat = false, color = true) {
  const t = new THREE.DataTexture(data, w, h);
  t.name = name;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.colorSpace = color ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.anisotropy = 8;
  t.generateMipmaps = repeat;
  t.needsUpdate = true;
  return t;
}

const linear = Array.from(
  { length: 256 },
  (_, i) => THREE.ColorManagement.toWorkingColorSpace(new THREE.Color(i / 255, 0, 0), THREE.SRGBColorSpace).r,
);
const srgb = (c) => round(255 * (1.055 * Math.pow(c, 1 / 2.4) - 0.055));

// Keep a separate, unscaled pyramid. Feeding boosted alpha into the next
// reduction expands the outline and eventually turns a spray into a rectangle.
function cutout(name, data, w, h) {
  const tex = texture(name, data, w, h);
  let coverage = 0;
  for (let i = 3; i < data.length; i += 4) if (data[i] >= 102) coverage++;
  coverage /= w * h;
  tex.mipmaps.push({ data, width: w, height: h });
  let raw = data;
  while (w > 1 || h > 1) {
    const W = max(1, w >> 1),
      H = max(1, h >> 1);
    const dst = new Uint8Array(W * H * 4),
      hist = new Uint32Array(256);
    for (let y = 0; y < H; y++)
      for (let x = 0; x < W; x++) {
        let a = 0,
          r = 0,
          g = 0,
          b = 0;
        for (let j = 0; j < 2; j++)
          for (let i = 0; i < 2; i++) {
            const k = (min(w - 1, 2 * x + i) + min(h - 1, 2 * y + j) * w) * 4,
              f = raw[k + 3];
            a += f;
            r += linear[raw[k]] * f;
            g += linear[raw[k + 1]] * f;
            b += linear[raw[k + 2]] * f;
          }
        const k = 4 * (x + y * W);
        if (a) {
          dst[k] = srgb(r / a);
          dst[k + 1] = srgb(g / a);
          dst[k + 2] = srgb(b / a);
        } else dst.set(raw.subarray(8 * (x + y * w), 8 * (x + y * w) + 3), k);
        hist[(dst[k + 3] = round(a / 4))]++;
      }
    raw = dst.slice();
    let threshold = 255,
      count = 0;
    const target = max(1, round(coverage * W * H));
    while (threshold > 1 && count + hist[threshold] < target) count += hist[threshold--];
    // Aim just above the discard boundary, keeping opaque interiors opaque.
    // Several texels can tie at the quantile, especially on the
    // first reduction of a binary mask. Spread the ties evenly.
    const gain = 103 / threshold;
    let carry = 0;
    for (let k = 3; k < dst.length; k += 4) {
      const a = dst[k];
      if (a === threshold) {
        carry += target - count;
        dst[k] = carry >= hist[a] ? max(104, a) : 100;
        if (carry >= hist[a]) carry -= hist[a];
      } else if (a < threshold) dst[k] = min(101, round(a * gain));
      else dst[k] = min(255, max(a, round(a * gain)));
    }
    tex.mipmaps.push({ data: dst, width: W, height: H });
    w = W;
    h = H;
  }
  return tex;
}

// Pixel-space sweep of a curved leaf, culm or tapering twig. The coordinate
// along the blade controls its profile, tip, veins and autumn pigment.
function spray(kind, seed) {
  const rand = random(seed),
    palm = kind === 'palm',
    grass = kind === 'blade',
    ear = kind === 'plume';
  const w = palm ? 256 : grass || ear ? 128 : 512,
    h = palm ? 1024 : 512;
  const data = new Uint8Array(w * h * 4);
  const stem = [124, 110, 82];
  const tint = (c, f) => c.map((v) => clamp(round(v * f), 76, 230));
  const green = () => tint([rand(94, 132), rand(138, 171), rand(78, 102)], rand(0.85, 1.12));
  for (let k = 0; k < data.length; k += 4) data.set([111, 139, 84], k);
  function stroke(x, y, X, Y, r, c, type = 'twig', bend = 0) {
    const dx = X - x,
      dy = Y - y,
      len = Math.hypot(dx, dy);
    if (len < 0.01) return;
    const pad = r + abs(bend) + 1,
      ix = max(1, floor(min(x, X) - pad)),
      iy = max(1, floor(min(y, Y) - pad));
    const ex = min(w - 2, max(x, X) + pad),
      ey = min(h - 2, max(y, Y) + pad);
    for (let j = iy; j <= ey; j++)
      for (let i = ix; i <= ex; i++) {
        const t = ((i - x) * dx + (j - y) * dy) / (len * len);
        if (t < 0 || t > 1) continue;
        const v = ((j - y) * dx - (i - x) * dy) / len - 4 * t * (1 - t) * bend;
        const s = abs(v) / r;
        if (s > 1) continue;
        let f = 1;
        if (type === 'twig') {
          if (s > 1 - 0.65 * t) continue;
        } else if (type === 'fan') {
          if (s > t * 1.2 || t + 0.17 * s * s + 0.13 * max(0, 1 - 7 * s) + 0.025 * sin(39 * s) > 1) continue;
          f = 0.94 + 0.06 * cos((25 * s) / t) + 0.06 * t;
        } else if (type === 'leaf') {
          if (s > Math.pow(4 * t * (1 - t), 0.77) * (0.86 + 0.25 * t) + 0.022 * sin(t * 83)) continue;
          f = 0.94 + 0.085 * t + 0.08 * (s < 0.044) + 0.03 * cos(38 * t - 9 * s);
        } else {
          if (s > 1 - t * t * t) continue;
          f = 0.95 + 0.08 * t + 0.06 * (s < 0.11);
        }
        const k = (j * w + i) * 4;
        for (let u = 0; u < 3; u++) data[k + u] = clamp(round(c[u] * f), 76, 230);
        data[k + 3] = 255;
      }
  }
  if (palm) {
    stroke(128, 2, 128, 1020, 6, [156, 154, 86]);
    for (const side of [-1, 1])
      for (let i = 0; i < 79; i++) {
        const t = (i + rand(0, 0.95)) / 79,
          y = 53 + t * 854;
        const x = side * rand(86, 118) * Math.pow(sin(0.28 + t * 2.82), 0.53);
        stroke(128, y, 128 + x, y + rand(48, 111), rand(3.2, 6.8), green(), 'blade', side * rand(-8, 11));
      }
  } else if (grass) {
    for (let i = 0; i < 7; i++) {
      const x = rand(27, 101);
      stroke(
        x,
        0,
        x + rand(-24, 24),
        rand(320, 508),
        rand(4, 11),
        tint([151, 163, 88], rand(0.8, 1.25)),
        'blade',
        rand(-22, 22),
      );
    }
  } else if (ear) {
    stroke(64, 0, 64, 508, 4, [210, 188, 139]);
    for (let i = 0; i < 210; i++) {
      const t = i / 210,
        y = 48 + 383 * t,
        side = i % 2 ? 1 : -1;
      stroke(
        64,
        y,
        64 + side * rand(9, 62) * (1 - 0.79 * t),
        y + rand(28, 76),
        rand(1, 4),
        tint([221, 205, 168], rand(0.77, 1.13)),
        'blade',
        rand(-6, 6),
      );
    }
  } else {
    const pine = kind === 'pine',
      fan = kind === 'ginkgo',
      cherry = kind === 'cherry';
    const leaf = () => {
      if (fan) return tint(rand() < 0.26 ? [167, 174, 84] : [224, 194, 83], rand(0.82, 1.07));
      if (cherry)
        return tint(
          [
            [183, 95, 76],
            [205, 133, 77],
            [154, 114, 81],
            [136, 142, 81],
            [174, 81, 77],
          ][floor(rand(0, 5))],
          rand(0.87, 1.12),
        );
      return green();
    };
    const shoots = [];
    stroke(256, 10, 248, 376, 6, stem);
    for (let i = 0; i < 11; i++) {
      const angle = (i - 5) * 0.32 + rand(-0.12, 0.12),
        y = rand(60, 165);
      const X = 256 + sin(angle) * rand(130, 177),
        Y = rand(145, 220) + cos(angle) * 198;
      stroke(256, y, X, Y, rand(2, 5), stem);
      for (let j = 0; j < (pine ? 4 : 10); j++) {
        const t = rand(0.22, 1);
        shoots.push([256 + (X - 256) * t, y + (Y - y) * t, angle + (j % 2 ? 1 : -1) * rand(0.38, 1.52)]);
      }
    }
    for (const [x, y, a] of shoots) {
      for (let i = 0; i < (pine ? 37 : 1); i++) {
        const angle = pine ? a * 0.64 + rand(-1.53, 1.53) : a,
          len = rand(42, 96);
        const X = clamp(x + sin(angle) * len, 12, 500),
          Y = clamp(y + cos(angle) * len, 10, 503);
        stroke(
          x,
          y,
          X,
          Y,
          pine ? rand(0.9, 2.3) : fan ? rand(21, 34) : rand(12, 23),
          leaf(),
          pine ? 'blade' : fan ? 'fan' : 'leaf',
          rand(-0.12, 0.12) * len,
        );
      }
    }
  }
  // Bleed the neighbouring pigment under the transparent border for filtering.
  for (let k = w * 4; k < data.length - w * 4; k += 4)
    if (!data[k + 3]) {
      for (const j of [k - 4, k + 4, k - 4 * w, k + 4 * w])
        if (data[j + 3]) {
          data.set(data.subarray(j, j + 3), k);
          break;
        }
    }
  return cutout(kind, data, w, h);
}

// Periodic value noise. Evaluate on the closed interval so the first and
// last texel (including the finite-difference normals) match exactly.
function bark(palm) {
  const n = 256,
    rand = random(711),
    grid = Float32Array.from({ length: n * n }, () => rand());
  function noise(u, v, x, y) {
    u *= x;
    v *= y;
    const i = floor(u),
      j = floor(v);
    const at = (a, b) => grid[((a + x) % x) + n * ((b + y) % y)];
    u -= i;
    v -= j;
    u *= u * (3 - 2 * u);
    v *= v * (3 - 2 * v);
    return (
      (1 - v) * ((1 - u) * at(i, j) + u * at(i + 1, j)) + v * ((1 - u) * at(i, j + 1) + u * at(i + 1, j + 1))
    );
  }
  const albedo = new Uint8Array(n * n * 4),
    normal = albedo.slice(),
    rough = albedo.slice();
  const height = new Float32Array(n * n);
  for (let j = 0; j < n; j++)
    for (let i = 0; i < n; i++) {
      const u = i / (n - 1),
        v = j / (n - 1),
        k = 4 * (j * n + i);
      const grit = noise(u, v, 128, 112),
        patch = noise(u, v, 9, 8);
      const x = u + 0.043 * patch + 0.013 * noise(u, v, 19, 13);
      let h;
      if (palm) {
        const t = 6 * u + 0.06 * patch,
          s = 5 * v + 0.08 * grit;
        h = 1 - Math.pow(max(abs(sin(Math.PI * (s + t))), abs(sin(Math.PI * (s - t)))), 9);
      } else {
        const split = noise(x, v, 39, 6);
        h = 0.38 * noise(x, v, 18, 4) + 0.32 * noise(x, v, 82, 17) + 0.3 * clamp((split - 0.28) * 6);
      }
      height[k / 4] = h + 0.24 * grit;
      const c = round(86 + 30 * h + 20 * patch + 15 * grit + (palm ? 11 : 0));
      albedo.set([c, c - 11, max(76, c - 23), 255], k);
      rough.set([255, round(207 + 40 * grit), 255, 255], k);
    }
  const sample = (i, j) => height[((i + n - 1) % (n - 1)) + ((j + n - 1) % (n - 1)) * n];
  for (let j = 0; j < n; j++)
    for (let i = 0; i < n; i++) {
      const d = V(sample(i - 1, j) - sample(i + 1, j), sample(i, j - 1) - sample(i, j + 1), 0.92).normalize();
      normal.set(
        [round(128 + 127 * d.x), round(128 + 127 * d.y), round(128 + 127 * d.z), 255],
        4 * (i + n * j),
      );
    }
  const name = palm ? 'leaf scars' : 'bark';
  return new THREE.MeshStandardMaterial({
    name,
    vertexColors: true,
    roughness: 1,
    map: texture(name, albedo, n, n, true),
    normalMap: texture(name + ' relief', normal, n, n, true, false),
    roughnessMap: texture(name + ' roughness', rough, n, n, true, false),
  });
}

class Batch {
  constructor(material) {
    this.material = material;
    this.positions = [];
    this.normals = [];
    this.colors = [];
    this.uv = [];
    this.indices = [];
  }
  vertex(p, n, c, u, v) {
    this.positions.push(p.x, p.y, p.z);
    this.normals.push(n.x, n.y, n.z);
    this.colors.push(...c);
    this.uv.push(u, v);
    return this.uv.length / 2 - 1;
  }
  quad(a, b, c, d) {
    this.indices.push(a, b, c, a, c, d);
  }
  finish() {
    const geometry = new THREE.BufferGeometry();
    for (const [name, data, size] of [
      ['position', this.positions, 3],
      ['normal', this.normals, 3],
      ['color', this.colors, 3],
      ['uv', this.uv, 2],
    ])
      geometry.setAttribute(name, new THREE.Float32BufferAttribute(data, size));
    geometry.setIndex(this.indices);
    return { geometry, material: this.material };
  }
}

function tube(batch, path, radii, sides, rand, tile, base = false) {
  let axis,
    prev,
    distance = rand(),
    phase = rand(),
    spin = rand(0, tau);
  const circumference = tau * radii[0],
    repeats = max(1, round(circumference / tile));
  for (let j = 0; j < path.length; j++) {
    const p = path[j],
      lo = max(j - 1, 0),
      hi = min(j + 1, path.length - 1);
    // Bisect the unit directions so a short internode cannot fold
    // through the preceding ring when its neighbour is much longer.
    const tangent = p.clone().sub(path[lo]).normalize().add(path[hi].clone().sub(p).normalize()).normalize();
    if (base && j === 0) tangent.copy(up);
    if (!axis) axis = abs(tangent.x) < 0.8 ? V(1) : V(0, 0, 1);
    const binormal = tangent.clone().cross(axis).normalize();
    axis = binormal.clone().cross(tangent);
    if (j) distance += p.distanceTo(path[j - 1]) / tile;
    const slope = (radii[lo] - radii[hi]) / path[hi].distanceTo(path[lo]);
    let start;
    for (let i = 0; i <= sides; i++) {
      const a = spin + (tau * (i % sides)) / sides;
      const dir = axis.clone().multiplyScalar(cos(a)).addScaledVector(binormal, sin(a));
      const r = radii[j] * (1 + sin(5 * a + 0.3 * j) * (base && j === 0 ? 0.17 : 0.045));
      const n = offset(dir, tangent, slope).normalize();
      const k = batch.vertex(
        offset(p, dir, r),
        n,
        [0.85, 0.84, 0.81],
        phase + (i * repeats) / sides,
        distance,
      );
      if (i === 0) start = k;
      else if (j) batch.quad(prev + i - 1, prev + i, k, k - 1);
    }
    prev = start;
  }
  // Buried bases and forks stay open. Close exposed cuts at the tips.
  const last = path.length - 1;
  const normal = path[last]
    .clone()
    .sub(path[last - 1])
    .normalize();
  const cut = batch.vertex(path[last], normal, [0.85, 0.84, 0.81], 0.5, 0.5);
  for (let i = 0; i <= sides; i++) {
    const pos = V().fromArray(batch.positions, 3 * (prev + i));
    const k = batch.vertex(
      pos,
      normal,
      [0.85, 0.84, 0.81],
      0.5 + cos((tau * i) / sides) * 0.4,
      0.5 + sin((tau * i) / sides) * 0.4,
    );
    if (i) batch.indices.push(cut, k - 1, k);
  }
}

function pigment(value, tone, rand) {
  const shift = rand(-0.064, 0.064);
  return tone.map((c, i) => clamp(value * c + (i === 0 ? shift : i === 1 ? -0.32 * shift : 0), 0.451, 1));
}

// A folded spray. Orient its visible front with the chosen outer hemisphere
// so DoubleSide's back-face flip stays consistent with the interpolated normals.
function card(batch, p, right, along, w, h, out, color, bend, mirror) {
  const face = right.clone().cross(along).normalize();
  if (face.dot(out) < 0) {
    right = right.clone().negate();
    face.negate();
  }
  const normal = blend(out, face, 0.3).normalize();
  const steps = bend ? 2 : 1;
  for (let i = 0; i <= steps; i++) {
    const u = i / steps,
      x = u - 0.5;
    for (let j = 0; j < 2; j++) {
      const y = j - 0.5;
      const q = offset(p, right, x * w)
        .addScaledVector(along, y * h)
        .addScaledVector(face, i === 1 ? bend * w : 0);
      const n = offset(normal, right, x * 0.79)
        .addScaledVector(along, y * 0.67)
        .normalize();
      const k = batch.vertex(q, n, color, mirror ? 1 - u : u, j);
      if (i && j) batch.quad(k - 3, k - 1, k, k - 2);
    }
  }
}

const forms = {
  // width, depth, nominal metres, number of scaffolds, crown floor, radius, colour
  camphor: [1.06, 1.01, 12, 16, 0.32, 0.38, [0.71, 0.85, 0.7]],
  chinquapin: [0.83, 0.85, 11, 15, 0.29, 0.3, [0.6, 0.68, 0.63]],
  cherry: [1.1, 1.0, 8, 15, 0.39, 0.42, [1, 0.88, 0.72]],
  pine: [0.94, 0.82, 9, 11, 0.35, 0.37, [0.56, 0.67, 0.7]],
  ginkgo: [0.6, 0.59, 12, 13, 0.34, 0.19, [1, 0.96, 0.78]],
  shrub: [1, 1, 1, 17, 0.175, 0.357, [0.77, 0.91, 0.68]],
};
function tree(name, lod, seed, wood, leaves) {
  const [, , metres, arms, bottom, spread, tone] = forms[name];
  const pine = name === 'pine',
    cherry = name === 'cherry',
    ginkgo = name === 'ginkgo',
    shrub = name === 'shrub';
  const rand = random(seed),
    detail = random(seed + 809 + lod),
    tile = 1.15 / metres;
  const trunk = pine
    ? [
        V(),
        V(0.025, 0.115),
        V(0.12, 0.26, 0.027),
        V(0.147, 0.41, 0.074),
        V(0.105, 0.53, 0.055),
        V(0.194, 0.65, 0.03),
        V(0.213, 0.79, -0.012),
        V(0.28, 0.893, -0.021),
      ]
    : [V()];
  if (!pine)
    for (let i = 1; i <= 7; i++) {
      const scale = ginkgo ? 0.009 : shrub ? 0.043 : 0.027;
      trunk.push(V(rand(-scale, scale), i * 0.128, rand(-scale, scale)));
    }
  const radius = shrub ? 0.034 : pine ? 0.025 : cherry ? 0.028 : ginkgo ? 0.018 : 0.024;
  const indices = lod === 2 ? [0, 2, 4, 7] : [0, 1, 2, 3, 4, 5, 6, 7];
  tube(
    wood,
    indices.map((i) => trunk[i]),
    indices.map((i) => radius * (i ? 1 - i * 0.126 : 1.45)),
    [11, 6, 3][lod],
    detail,
    tile,
    true,
  );
  const centre = V(pine ? 0.15 : 0, 0.61, 0);
  // In dense crowns the upper limbs disappear behind foliage at 450 m.
  const visibleArms = pine || cherry ? arms : 6;
  // Keep architecture RNG consumption identical across detail levels.
  const clusters = [],
    terminals = [];
  for (let i = 0; i < arms; i++) {
    const t = i / (arms - 1),
      a = i * 2.39996 + rand(-0.4, 0.4);
    const level = shrub ? 0.49 + t * 4.6 : 1.13 + t * (cherry ? 4.24 : 5.12);

    const low = indices.filter((k) => k <= level).at(-1),
      high = indices.find((k) => k > level);
    const origin = blend(trunk[low], trunk[high], (level - low) / (high - low));
    const profile = shrub
      ? sqrt(max(0.02, 1 - (t - 0.34) ** 2 * 2.24))
      : ginkgo
        ? 1 - 0.64 * t
        : pine
          ? 1 - 0.43 * t
          : sqrt(max(0.025, 1 - (t - 0.26) ** 2 * 1.77));
    const extent = spread * profile * rand(0.81, 1.14);
    const y = bottom + (0.91 - bottom) * t + rand(-0.034, 0.034);
    const end = radial(a, extent, y).add(V(pine ? origin.x : 0, 0, pine ? origin.z : 0));
    const elbow = blend(origin, end, 0.39).add(radial(a + 1.57, rand(-0.055, 0.055), rand(-0.06, 0.04)));
    const fork = blend(elbow, end, 0.54).add(
      radial(a + 1.57, rand(-0.05, 0.05), pine ? -0.055 : rand(-0.04, 0.04)),
    );
    const r = radius * (0.59 - 0.36 * t);
    const sweep = blend(origin, elbow, 0.48).add(radial(a + 1.57, detail(-0.015, 0.015), 0.014));
    if (lod < 2) {
      if (lod === 0)
        tube(
          wood,
          [origin, sweep, elbow, fork, end],
          [r, 0.86 * r, 0.72 * r, 0.45 * r, 0.14 * r],
          6,
          detail,
          tile,
        );
      else tube(wood, [origin, fork, end], [r, 0.45 * r, 0.08 * r], 3, detail, tile);
    }
    if (lod === 2 && i < visibleArms) {
      const axis = end.clone().sub(origin).normalize(),
        u = axis
          .clone()
          .cross(V(0, 0, 1))
          .normalize();
      const tip = wood.vertex(end, axis, [0.8, 0.8, 0.8], 0, 1);
      for (let k = 0; k < 4; k++) {
        const d = u.clone().applyAxisAngle(axis, (tau * (k % 3)) / 3);
        const v = wood.vertex(offset(origin, d, r * 1.35), d, [0.8, 0.8, 0.8], k / 3, 0);
        if (k) wood.indices.push(v - 1, v, tip);
      }
    }
    const count = cherry ? 7 : pine ? 5 : 4;
    const autumn = rand(0.72, 1.12);
    for (let k = 0; k < count; k++) {
      const angle = a + k * 2.4 + rand(-0.45, 0.45);
      const root = k % 3 === 0 || (cherry && k === 2) ? elbow : fork;
      const tip =
        k === 0
          ? end
          : blend(root, end, rand(cherry ? 0.05 : 0.28, 0.96)).add(
              radial(
                angle,
                rand(0.048, ginkgo ? 0.089 : cherry ? 0.174 : 0.134),
                pine ? rand(-0.032, 0.036) : rand(cherry ? -0.045 : -0.02, 0.137),
              ),
            );
      if (cherry) {
        tip.y += 0.04 * (k % 2);
        clusters.push({ tip: blend(root, tip, 0.54), a: angle, autumn, scale: 0.59 });
      }
      const kink = k ? rand(-0.035, 0.035) : 0;
      if (k && lod === 0) {
        const mid = blend(root, tip, 0.56).add(radial(angle + 1.57, kink, -0.023));
        tube(wood, [root, mid, tip], [r * 0.45, r * 0.27, 0.0015], 4, detail, tile);
        if (cherry) {
          const twig = mid.clone().add(radial(angle + 1.8, 0.068, detail(0.024, 0.1)));
          tube(wood, [mid, twig], [0.0026, 0.00065], 3, detail, tile);
        }
      }
      const spray = { tip, a: angle, autumn, scale: rand(0.78, 1.17), end };
      clusters.push(spray);
      if (!k) terminals.push(spray);
    }
  }
  const budget = lod === 0 ? 1950 : lod === 1 ? 800 - arms * 6 : floor((128 - 3 * visibleArms) / 2);
  const size = pine ? 0.103 : cherry ? 0.083 : ginkgo ? 0.103 : shrub ? 0.139 : 0.145;
  const scatter = pine ? 0.099 : cherry ? 0.093 : ginkgo ? 0.086 : 0.121;
  for (let i = 0; i < budget; i++) {
    // Reserve one of the distant cards for the end of every limb.
    const group =
      lod !== 2
        ? clusters[i % clusters.length]
        : i < arms
          ? terminals[i]
          : clusters[floor(((i - arms + 0.5) * clusters.length) / (budget - arms))];
    const { tip, a, autumn, scale, end } = group;
    const angle = detail(0, tau),
      v = detail(-1, 1),
      f = scatter * scale * (lod === 2 ? 0 : Math.cbrt(detail()));
    const delta = radial(angle, sqrt(1 - v * v) * f, v * f * (pine ? 0.28 : 1));
    const p = lod === 2 && end ? blend(tip, end, 0.34) : tip.clone().add(delta);
    if (shrub) {
      // Skirt of low foliage around the interior forks.
      if (i % 5 === 0) p.copy(radial(i * 2.4, detail(0.08, 0.34), detail(0.09, 0.28)));
      p.y = 0.1 + 0.84 * p.y;
    }
    const out = p
      .clone()
      .sub(centre)
      .normalize()
      .multiplyScalar(0.54)
      .addScaledVector(delta, 6)
      .addScaledVector(up, pine ? 0.69 : 0.35)
      .normalize();
    const yaw = lod === 2 ? a : angle + detail(-1.46, 1.46);
    const pitch =
      lod === 2 && i < arms ? (pine ? 0.67 : 1.18) : pine ? detail(-0.12, 1.07) : detail(-0.45, 1.58);
    const along = radial(yaw, cos(pitch), sin(pitch));
    const right = radial(yaw + tau / 4).applyAxisAngle(along, detail(-1.16, 1.16));
    const w =
      lod === 2
        ? size * detail(0.93, 1.12) * (pine || cherry ? 4.6 : 3.68)
        : size * detail(0.76, 1.32) * scale * (lod === 0 ? 1 : cherry ? 1.89 : 1.54);
    const h = w * detail(0.81, 1.24) * (pine ? 0.62 : 1);
    p.y = max(p.y, 0.5 * (abs(right.y) * w + abs(along.y) * h) + (lod === 0 ? 0.045 : 0.006));
    const occlusion = 0.69 + 0.23 * p.y + 0.16 * clamp(p.distanceTo(centre) * 2) + detail(-0.11, 0.09);
    const c = pigment(occlusion, tone, detail);
    if (cherry) {
      c[0] = clamp(c[0] * autumn, 0.451, 1);
      c[1] = clamp(c[1] * (1.7 - 0.71 * autumn), 0.451, 1);
    }
    card(leaves, p, right, along, w, h, out, c, lod === 0 ? detail(0.054, 0.18) : 0, detail() > 0.5);
  }
}

// Clip sprays crossing the tile boundary, carrying their UVs and normals
// across the cut. The adjoining instance supplies the other half.
function wrapHedge(src, dst) {
  const vertex = (i) => [
    ...src.positions.slice(i * 3, i * 3 + 3),
    ...src.normals.slice(i * 3, i * 3 + 3),
    ...src.colors.slice(i * 3, i * 3 + 3),
    ...src.uv.slice(i * 2, i * 2 + 2),
  ];
  function clip(poly, side) {
    const out = [];
    for (let j = 0; j < poly.length; j++) {
      const a = poly[j],
        b = poly[(j + 1) % poly.length];
      if (a[0] * side <= 0.5) out.push(a);
      if ((a[0] - 0.5 * side) * (b[0] - 0.5 * side) < 0) {
        const t = (0.5 * side - a[0]) / (b[0] - a[0]);
        out.push(a.map((x, k) => x + (b[k] - x) * t));
      }
    }
    return out;
  }
  for (let i = 0; i < src.indices.length; i += 3) {
    const tri = src.indices.slice(i, i + 3).map(vertex);
    for (const shift of [0, 1, -1]) {
      if (shift && tri.every((a) => a[0] * shift >= -0.5)) continue;
      const poly = clip(
        clip(
          tri.map((v) => [v[0] + shift, ...v.slice(1)]),
          1,
        ),
        -1,
      );
      const ids = poly.map((a) =>
        dst.vertex(V(...a), V(...a.slice(3)).normalize(), a.slice(6, 9), a[9], a[10]),
      );
      for (let j = 2; j < ids.length; j++) dst.indices.push(ids[0], ids[j - 1], ids[j]);
    }
  }
}

function hedge(lod, dst) {
  const rand = random(692),
    src = new Batch(dst.material);
  const n = [25, 9, 3][lod],
    layers = [3, 2, 1][lod];
  for (const side of [1, -1, 0]) {
    const normal = side ? V(0, 0, side) : up;
    const m = side ? n : round(0.6 * n);
    for (let j = 0; j < m; j++)
      for (let i = 0; i < n; i++)
        for (let l = 0; l < layers; l++) {
          const x = (i + rand(0.12, 0.88)) / n - 0.5,
            y = (j + rand(0.2, 0.8)) / m;
          const depth = rand(0.018, 0.046) + 0.025 * l;
          const p = side ? V(x, y, side * (0.3 - depth)) : V(x, 1 - depth, 0.6 * (y - 0.5));
          const width = (rand(2.15, 3.22) / n) * (lod === 2 ? 0.79 : 1);
          const roll = [0.85, 0.56, 0.33][lod];
          const right = V(1, 0, 0).applyAxisAngle(normal, rand(-roll, roll));
          const along = normal.clone().cross(right).applyAxisAngle(right, rand(-roll, roll));
          const out = normal
            .clone()
            .addScaledVector(up, side ? 0.3 : 0)
            .normalize();
          const c = pigment(rand(0.76, 1.04) - l * 0.09 + 0.09 * p.y, [0.74, 0.92, 0.7], rand);
          card(src, p, right, along, width, width * rand(0.77, 1.19), out, c, 0, rand() < 0.5);
        }
  }
  // Fill the exposed ends with staggered sprays. Recess them enough
  // to leave the cut line clear when segments meet.
  const rows = [13, 6, 2][lod],
    cols = [7, 3, 2][lod];
  for (const side of [-1, 1])
    for (let j = 0; j < rows; j++)
      for (let i = 0; i < cols; i++) {
        const p = V(side * rand(0.38, 0.454), (j + 0.5) / rows, 0.43 * ((i + 0.5) / cols - 0.5));
        const width = 2.38 / rows;
        const right = V(0, 0, 1).applyAxisAngle(up, rand(-0.07, 0.07));
        card(
          src,
          p,
          right,
          up,
          width * (lod === 2 ? 0.36 : 0.86),
          width * (lod === 2 ? 0.69 : 1),
          V(side, 0, 0),
          pigment(rand(0.64, 0.82), [0.74, 0.92, 0.7], rand),
          0,
          rand() < 0.5,
        );
      }
  wrapHedge(src, dst);
}

// Taper is in the alpha texture. Subdivide along the rachis for the arch
// and across it for the two drooping ranks of pinnae.
function ribbon(batch, path, width, right, color, fold) {
  const across = fold ? 2 : 1;
  for (let j = 0; j < path.length; j++) {
    const t = j / (path.length - 1);
    const tangent = path[min(j + 1, path.length - 1)]
      .clone()
      .sub(path[max(0, j - 1)])
      .normalize();
    const face = right.clone().cross(tangent).normalize();
    for (let i = 0; i <= across; i++) {
      const x = i / across - 0.5;
      const p = offset(path[j], right, x * width).addScaledVector(up, -fold * abs(x) * sin(t * Math.PI));
      const n = offset(face, right, x * 0.91).normalize();
      const k = batch.vertex(p, n, color, i / across, t);
      if (j && i) batch.quad(k - across - 2, k - across - 1, k, k - 1);
    }
  }
}

function palm(lod, wood, leaves) {
  const rand = random(1081),
    detail = random(33),
    n = [22, 10, 4][lod],
    path = [],
    radii = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    path.push(V(0.052 * t * t, 0.72 * t, 0.014 * sin(4 * t)));
    radii.push(0.031 + 0.013 * Math.exp(-t * 16) + 0.016 * t ** 9 + 0.0016 * sin(i * 2));
  }
  tube(wood, path, radii, [14, 8, 4][lod], detail, 0.16, true);
  const count = [80, 47, 24][lod],
    steps = [20, 7, 2][lod];
  for (let i = 0; i < count; i++) {
    const t = ((i * 17) % 80) / 79,
      yaw = i * 2.39996 + rand(-0.1, 0.1);
    const pitch = 1.53 - 1.7 * t + rand(-0.12, 0.12),
      curl = rand(0.84, 1.63) + t * 0.66;
    const length = rand(0.35, 0.45) * (1 - 0.27 * t ** 6),
      origin = offset(path[n], up, 0.042 - 0.077 * t);
    const points = [];
    for (let j = 0; j <= steps; j++) {
      const u = j / steps,
        a = pitch - curl * u;
      const reach = ((sin(pitch) - sin(a)) * length) / curl,
        height = ((cos(a) - cos(pitch)) * length) / curl;
      points.push(origin.clone().add(radial(yaw, reach, height)));
    }
    const c = pigment(rand(0.83, 1.06), t > 0.85 ? [1, 0.55, 0.45] : [0.72, 0.87, 0.75], rand);
    ribbon(
      leaves,
      points,
      rand(0.07, 0.116) * [1, 1.19, 1.55][lod],
      radial(yaw + tau / 4),
      c,
      lod < 2 ? 0.056 : 0,
    );
  }
}

function tuft(lod, heads, leaves) {
  const rand = random(1136),
    n = [15, 8, 4][lod],
    steps = [11, 5, 2][lod];
  for (let i = 0; i < n; i++) {
    const yaw = rand(0, tau),
      h = rand(0.66, 0.89),
      reach = rand(0.04, 0.31),
      p = radial(yaw, rand(0.01, 0.075));
    const path = [];
    for (let j = 0; j <= steps; j++) {
      const t = j / steps;
      path.push(p.clone().add(radial(yaw, reach * t * t, h * t)));
    }
    const c = pigment(1, [1, 0.95, 0.81], rand);
    // Reuse the opaque centre of the plume for the culm.
    const start = heads.uv.length;
    tube(
      heads,
      path,
      path.map(() => (lod === 2 ? 0.006 : 0.0022)),
      3,
      rand,
      0.15,
      true,
    );
    for (let j = start; j < heads.uv.length; j += 2) {
      heads.uv[j] = 0.496 + 0.001 * heads.uv[j];
      heads.uv[j + 1] = 0.27 + 0.002 * heads.uv[j + 1];
    }
    const ear = [];
    for (let j = 0; j <= steps; j++) {
      const t = j / steps;
      ear.push(path[steps].clone().add(radial(yaw, 0.11 * t * t, 0.16 * t - 0.043 * t * t)));
    }
    for (let j = 0; j < (lod === 2 ? 1 : 2); j++)
      ribbon(heads, ear, lod === 2 ? 0.09 : 0.047, radial(yaw + j * 1.57), c, 0);
  }
  for (let i = 0; i < [325, 121, 18][lod]; i++) {
    const yaw = rand(0, tau),
      origin = radial(yaw, rand(0, 0.126));
    const length = rand(0.31, 0.85),
      curl = rand(0.4, 2.59),
      pitch = rand(1.07, 1.61);
    const path = [];
    for (let j = 0; j <= steps; j++) {
      const a = pitch - (curl * j) / steps;
      const h = (length * (cos(a) - cos(pitch))) / curl;
      path.push(
        origin.clone().add(radial(yaw, (length * (sin(pitch) - sin(a))) / curl, max((0.028 * j) / steps, h))),
      );
    }
    ribbon(
      leaves,
      path,
      rand(0.036, 0.079) * [1, 1.45, 2.8][lod],
      radial(yaw + 1.57),
      pigment(rand(0.74, 1.05), rand() < 0.26 ? [1, 0.76, 0.56] : [0.81, 0.96, 0.7], rand),
      0,
    );
  }
}

function fit(parts, name, width, depth) {
  const box = new THREE.Box3();
  for (const { geometry: g } of parts) {
    g.computeBoundingBox();
    box.union(g.boundingBox);
  }
  const size = box.getSize(V()),
    centre = box.getCenter(V());
  const hedge = name === 'hedge';
  for (const { geometry: g } of parts) {
    if (hedge) g.translate(0, -box.min.y, -centre.z);
    g.scale(width / size.x, 1 / size.y, depth / size.z);
    g.computeBoundingBox();
    g.computeBoundingSphere();
  }
}

export function buildTreeKit() {
  const wood = bark(false),
    scars = bark(true);
  const materials = new Map();
  function foliage(kind) {
    if (!materials.has(kind))
      materials.set(
        kind,
        new THREE.MeshStandardMaterial({
          name: kind,
          vertexColors: true,
          map: spray(kind, 923 + kind.charCodeAt(0)),
          roughness: 0.82,
          side: THREE.DoubleSide,
          alphaTest: 0.4,
          alphaToCoverage: false,
        }),
      );
    return materials.get(kind);
  }
  const dims = { ...forms, hedge: [1, 0.6], grassTuft: [1.1, 1.07], palm: [0.84, 0.84] };
  const species = Object.keys(dims).map((name, i) => {
    const [width, depth] = dims[name];
    const kind = ['cherry', 'pine', 'ginkgo', 'palm'].includes(name)
      ? name
      : name === 'grassTuft'
        ? 'blade'
        : 'broadleaf';
    const lods = [120, 450, Infinity].map((maxDist, lod) => {
      const a = new Batch(name === 'palm' ? scars : name === 'grassTuft' ? foliage('plume') : wood);
      const b = new Batch(foliage(kind));
      if (name === 'hedge') hedge(lod, b);
      else if (name === 'grassTuft') tuft(lod, a, b);
      else if (name === 'palm') palm(lod, a, b);
      else tree(name, lod, 3911 + i * 759, a, b);
      const parts = (a.indices.length ? [a, b] : [b]).map((batch) => batch.finish());
      fit(parts, name, width, depth);
      return { maxDist, parts };
    });
    return { name, width, lods };
  });
  return { species };
}
