import * as THREE from 'three';

// Albedo is authored in sRGB byte units. Height is in mm, with +v up the image.
const { min, max, abs, floor, round, sqrt, cos, sin, PI } = Math;
const tau = 2 * PI;
const sat = (x) => min(1, max(0, x));
const ease = (x) => x * x * (3 - 2 * x);
const smooth = (x) => ease(sat(x));
const fract = (x) => x - floor(x);
const mix = (a, b, t) => a + (b - a) * t;
const wrap = (x, n) => ((x % n) + n) % n;
const joint = (x) => abs(fract(x + 0.5) - 0.5);
// Inward rounding of linear [0.03, 0.80] after the sRGB transfer function.
const channel = (x) => round(min(231, max(49, x)));

function rng(seed) {
  return () => {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
}

function texture(data, n, name, color = false) {
  const type = data instanceof Uint16Array ? THREE.HalfFloatType : THREE.UnsignedByteType;
  const t = new THREE.DataTexture(data, n, n, THREE.RGBAFormat, type);
  t.name = name;
  t.colorSpace = color ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.magFilter = THREE.LinearFilter;
  t.anisotropy = 8;
  t.needsUpdate = true;
  return t;
}

// Sample a torus at texel centres. Interpolate scanlines first so even the
// finest octaves require only two reads and one lerp per output texel.
function field(n, random, layers) {
  const result = new Float32Array(n * n);
  const x0 = new Int32Array(n),
    fx = new Float32Array(n);
  for (const [w, weight, h = w] of layers) {
    const grid = new Float32Array(w * h);
    for (let j = 0; j < grid.length; j++) grid[j] = weight * (2 * random() - 1);
    const line = new Float32Array(w + 1);
    const ox = random(),
      oy = random();
    for (let x = 0; x < n; x++) {
      const u = ((x + 0.5) * w) / n + ox;
      x0[x] = floor(u) % w;
      fx[x] = ease(fract(u));
    }
    for (let y = 0, i = 0; y < n; y++) {
      const v = ((y + 0.5) * h) / n + oy;
      const a = (floor(v) % h) * w,
        b = (a + w) % grid.length,
        t = ease(fract(v));
      for (let k = 0; k < w; k++) line[k] = mix(grid[a + k], grid[b + k], t);
      line[w] = line[0];
      for (let x = 0; x < n; x++, i++) {
        const j = x0[x];
        result[i] += mix(line[j], line[j + 1], fx[x]);
      }
    }
  }
  return result;
}

// Tapered strokes with subpixel coverage, including at repeat boundaries.
function stroke(buf, n, x, y, dx, dy, radius, value, taper = 0, replace = false) {
  const l2 = dx * dx + dy * dy || 1;
  const right = Math.ceil(x + max(dx, 0) + radius + 0.5);
  const top = Math.ceil(y + max(dy, 0) + radius + 0.5);
  for (let j = floor(y + min(0, dy) - radius); j <= top; j++) {
    const row = wrap(j, n) * n;
    for (let k = floor(x + min(0, dx) - radius); k <= right; k++) {
      const t = sat(((k - x) * dx + (j - y) * dy) / l2);
      const a = k - x - t * dx,
        b = j - y - t * dy;
      const alpha = sat(0.5 + radius * (1 - taper * t) - sqrt(a * a + b * b)) * min(1, 2 * radius);
      if (alpha > 0) {
        const i = row + wrap(k, n);
        buf[i] = replace ? mix(buf[i], value, alpha) : max(buf[i], value * alpha);
      }
    }
  }
}

function fractures(n, random, count, scale) {
  const mask = new Float32Array(n * n);
  function split(x, y, dx, dy, r, depth) {
    if (!depth) {
      stroke(mask, n, x, y, dx, dy, r, 0.65 + 0.35 * random());
      return;
    }
    const d = (random() - 0.5) * 0.43;
    const a = dx * 0.5 - dy * d,
      b = dy * 0.5 + dx * d;
    split(x, y, a, b, r, depth - 1);
    split(x + a, y + b, dx - a, dy - b, r * 0.94, depth - 1);
    if (depth >= 3 && random() < 0.22) split(x + a, y + b, -b * 0.77, a * 0.77, r * 0.72, depth - 2);
  }
  for (let j = 0; j < count; j++) {
    const angle = tau * random(),
      len = (0.05 + 0.26 * random()) * scale * n;
    split(n * random(), n * random(), len * cos(angle), len * sin(angle), ((0.4 + 0.65 * random()) * n) / 1024, 6);
  }
  return mask;
}

// Overlapping shards. Each has a skewed outline, an irregular plateau and
// fractured planes. The same fragment owns pigment, elevation and finish.
function stones(n, random, density, width, scatter) {
  const relief = new Float32Array(n * n),
    pigment = new Float32Array(n * n);
  const count = round(density / (width * width));
  for (let k = 0; k < count; k++) {
    const cx = random() * n,
      cy = random() * n;
    const angle = tau * random(),
      c = cos(angle),
      s = sin(angle);
    const r = width * n * (0.46 + 0.83 * random()),
      aspect = 1.03 + random() * 0.95;
    const top = 0.4 + 0.56 * random(),
      tilt = random() - 0.5,
      skew = random() - 0.5;
    const tone = (random() + random() - 1) * scatter;
    const bevel = 0.74 + 0.48 * random(),
      cut = 0.7 + random() * 0.54;
    const bound = Math.ceil(1.45 * r);
    for (let y = floor(cy) - bound; y <= cy + bound; y++) {
      const row = n * wrap(y, n);
      for (let x = floor(cx) - bound; x <= cx + bound; x++) {
        const a = ((x - cx) * c + (y - cy) * s) / r,
          b = (((y - cy) * c - (x - cx) * s) * aspect) / r;
        const dist = max(
          abs(a + skew * b * 0.36),
          abs(b + tilt * a * 0.31),
          (a + b) * 0.74,
          (-a - b) * 0.65,
          (b - a) * bevel * 0.76,
          (a - b) * cut * 0.78,
        );
        if (dist >= 1) continue;
        const i = row + wrap(x, n);
        const h =
          top * min((1 - dist) * 2.55, 1 + tilt * b * 0.63 - 0.4 * abs(a + skew * b), 0.95 + skew * a - 0.3 * b);
        if (h > relief[i]) {
          relief[i] = h;
          pigment[i] = tone;
        }
      }
    }
  }
  return { relief, pigment };
}

function turf(n, random) {
  const blades = new Float32Array(n * n);
  for (let j = 0; j < 41000; j++) {
    const x = random() * n,
      y = random() * n,
      wind = tau * random();
    const dry = random() < 0.22;
    for (let k = 0; k < 6; k++) {
      const a = wind + (random() - 0.5) * 3.5;
      const l = (0.002 + 0.014 * random()) * n;
      const value = dry ? 0.48 + 0.52 * random() : random() * 1.12 - 0.77;
      stroke(blades, n, x, y, l * cos(a), l * sin(a), n * (0.00032 + 0.00072 * random()), value, 0.91, true);
    }
  }
  return blades;
}

function finish(name, n, tile, roughness, color, rough, height) {
  const normals = new Uint8Array(4 * n * n);
  // Central differences span two texels. Use the same wrapped neighbours
  // as the sampler, with OpenGL tangent-space signs and DataTexture.flipY=false.
  const scale = n / (2000 * tile);
  for (let y = 0, i = 0; y < n; y++) {
    const below = (y ? y - 1 : n - 1) * n,
      above = (y === n - 1 ? 0 : y + 1) * n;
    for (let x = 0; x < n; x++, i++) {
      const dx = (height[x ? i - 1 : i + n - 1] - height[x === n - 1 ? i - n + 1 : i + 1]) * scale;
      const dy = (height[below + x] - height[above + x]) * scale;
      const z = 127.5 / sqrt(1 + dx * dx + dy * dy);
      normals[i * 4] = round(127.5 + dx * z);
      normals[i * 4 + 1] = round(127.5 + dy * z);
      normals[i * 4 + 2] = round(127.5 + z);
      normals[i * 4 + 3] = 255;
    }
  }
  return {
    map: texture(color, n, name, true),
    normalMap: texture(normals, n, name + '.normal'),
    roughnessMap: texture(rough, n, name + '.roughness'),
    tile,
    roughness,
    metalness: 0,
  };
}

function surface(n, name, tile, roughness, seed, prepare) {
  const random = rng(seed);
  const noise = (...layers) => field(n, random, layers);
  const broad = noise([4, 0.78], [9, 0.52], [19, 0.32], [39, 0.2]);
  const mid = noise([28, 0.77], [63, 0.6], [127, 0.37], [255, 0.2]);
  const grit = noise([179, 0.85], [377, 0.68], [733, 0.51]);
  const color = new Uint8Array(4 * n * n),
    rough = new Uint8Array(4 * n * n);
  const height = new Float32Array(n * n);
  // q is the final roughness. MeshStandardMaterial multiplies its scalar
  // by the green channel, so compensate for the scalar during encoding.
  const out = (i, r, g, b, h, q) => {
    const j = 4 * i;
    color[j] = channel(r);
    color[j + 1] = channel(g);
    color[j + 2] = channel(b);
    height[i] = h;
    rough[j] = rough[j + 1] = rough[j + 2] = round(255 * sat(q / roughness));
    color[j + 3] = rough[j + 3] = 255;
  };
  // All samplers receive the index, tile coordinates and four noise bands
  // (broad variation b, mottling m, grit g, independent pixel grain p).
  const sample = prepare(out, random, noise);
  for (let y = 0, i = 0; y < n; y++) {
    const v = (y + 0.5) / n;
    for (let x = 0; x < n; x++, i++) {
      sample(i, (x + 0.5) / n, v, broad[i], mid[i], grit[i], random() * 2 - 1);
    }
  }
  return finish(name, n, tile, roughness, color, rough, height);
}

function validate(n) {
  if (!Number.isSafeInteger(n) || n < 1) throw new RangeError('Expected a positive integer texture size');
}

export function buildSurfaces({ size = 1024 } = {}) {
  validate(size);
  const n = size,
    result = {};
  const add = (name, tile, roughness, seed, prepare) => {
    result[name] = surface(n, name, tile, roughness, seed, prepare);
  };

  add('asphalt', 6, 0.98, 341, (out, random, noise) => {
    const crack = fractures(n, random, 13, 1);
    const tracks = noise([14, 0.7, 3], [47, 0.36, 5], [94, 0.24, 9]);
    return (i, u, v, b, m, g, p) => {
      const tyre =
        smooth((0.064 - joint(u * 2 + 0.27 + 0.009 * b)) * 22) +
        smooth((0.073 - joint(u * 2 - 0.24 + 0.009 * b)) * 19);
      // Saw cuts for utility trenches and a smaller, eroded hand patch.
      const trench = min(0.048 - joint(u - 0.24), 0.123 - joint(v - 0.06));
      const cut = min(0.085 - joint(u - 0.793), 0.037 - joint(v - 0.42));
      const fill = 0.043 - sqrt(joint(u + 0.43) ** 2 + 0.42 * joint(v - 0.73) ** 2) + 0.012 * m;
      const border = max(trench, cut, fill) + 0.002 * m + 0.0016 * g;
      const repair = smooth(border * 425 + 0.5);
      const tar = smooth((0.003 - abs(border)) * 400);
      const fleck = max(0, g + 0.7 * p - 0.47);
      const wear = tyre * (0.74 + 0.26 * b) + tracks[i] * 0.45;
      const a =
        89 +
        7 * b +
        5 * m +
        13 * g +
        13 * p +
        fleck * 23 -
        7 * wear -
        (6 + 3 * tracks[i] + 2 * b) * repair -
        14 * tar -
        39 * crack[i];
      out(
        i,
        a + 1 + 2 * m,
        a,
        a - 1 - 3 * m,
        (g * 0.98 + p * 0.8 + fleck * 0.5) * (1 - 0.26 * repair) - 3 * crack[i] + 2 * repair,
        0.84 - 0.09 * wear - 0.064 * repair - 0.06 * g + 0.065 * p,
      );
    };
  });

  add('roadPaint', 3, 0.95, 248, (out, random, noise) => {
    const crack = fractures(n, random, 51, 0.63);
    const scuff = noise([74, 0.75, 13], [163, 0.46, 41], [350, 0.33, 110]);
    return (i, u, v, b, m, g, p) => {
      // Fragmented edge erosion near the side of a stripe. The host
      // supplies the outline of the marking, so keep the field opaque.
      const edge =
        smooth((0.006 + 0.006 * m + 0.005 * g - joint(u - 0.025)) * 230) *
        smooth((0.32 * b + 0.45 * m + 0.32 * g + 0.31 * p + 0.5 * scuff[i] - 0.12) * 3);
      const loss = max(
        edge,
        smooth((0.49 * m + 0.55 * scuff[i] + 0.42 * g + 0.28 * p + 0.2 * b - 0.63) * 3.7),
        crack[i],
      );
      const a = mix(216 + 5 * b + 4 * m + 5 * g + 5 * p - 8 * scuff[i], 86 + 12 * g + 12 * p, loss);
      out(i, a + 2, a + 1, a - 4, 0.42 * g + 0.43 * p - 1.7 * loss, 0.66 + 0.17 * loss + 0.085 * p + 0.046 * g);
    };
  });

  add('concrete', 4, 0.98, 901, (out, random, noise) => {
    const stain = noise([11, 0.7, 4], [35, 0.5, 9], [93, 0.36, 23], [229, 0.25, 55]);
    const crack = fractures(n, random, 8, 0.76);
    const slabs = Array.from({ length: 8 }, () => random() * 10 - 5);
    return (i, u, v, b, m, g, p) => {
      const x = (u + 0.137) * 2,
        y = (v + 0.083) * 4;
      const d = min(joint(x) * 2000, joint(y) * 1000) + 1.4 * g + 0.8 * p;
      const gap = smooth((6 - d) / 4);
      const dirt = smooth((stain[i] + 0.45 * m + 0.24 * g - 0.29) * 1.8);
      const pits = smooth((g + 0.46 * p - 0.96) * 4);
      const a =
        164 +
        slabs[(floor(x) % 2) + (floor(y) % 4) * 2] +
        10 * b +
        7 * m +
        6 * g +
        5 * p -
        dirt * 18 -
        60 * gap -
        19 * pits -
        36 * crack[i];
      out(
        i,
        a + 3,
        a + 1,
        a - 5 - 5 * dirt,
        0.52 * m + 0.36 * g + 0.23 * p - 1.6 * pits - 6 * gap - 1.7 * crack[i],
        0.81 + 0.055 * m + 0.055 * p + 0.084 * dirt + 0.08 * gap,
      );
    };
  });

  add('plaster', 3, 0.98, 23, (out, random, noise) => {
    const rain = noise([38, 0.7, 4], [133, 0.34, 13]);
    return (i, u, v, b, m, g, p) => {
      const spray = smooth(0.34 + 0.74 * g + 0.42 * p);
      const a = 201 + 4 * b + 2.2 * m + 4 * p + 5 * spray - 9 * max(0, rain[i] + 0.3 * m - 0.26);
      out(i, a, a, a, 0.23 * m + 0.17 * g + 0.21 * p + 0.92 * spray, 0.86 + 0.08 * spray + 0.047 * p);
    };
  });

  add('siding', 3.03, 0.9, 711, (out, random, noise) => {
    const drag = noise([13, 0.74, 128], [46, 0.48, 348], [112, 0.3, 683]);
    const rows = Array.from({ length: 20 }, () => random() * 7 - 3.5);
    return (i, u, v, b, m, g, p) => {
      const y = 20 * v + 0.27,
        d = joint(y) * 151.5 + 0.46 * g;
      const recess = smooth((6 - d) / 4.2),
        seam = smooth((5 - 3030 * joint(u + 0.31)) / 2);
      const a =
        193 + rows[floor(y) % 20] + 3 * b + 2 * m + 3 * g + 3 * p + 6 * drag[i] - max(41 * recess, 53 * seam);
      out(
        i,
        a,
        a,
        a,
        0.32 * g + 0.19 * p + 0.65 * drag[i] + 2.8 * (1 - fract(y)) - 5 * recess - 4 * seam,
        0.69 + 0.072 * drag[i] + 0.061 * p + 0.09 * recess,
      );
    };
  });

  add('wallTile', 1.9, 0.94, 223, (out, random) => {
    const pieces = Array.from({ length: 722 }, () => [random() * 23 - 11, random() - 0.5, random() - 0.5]);
    return (i, u, v, b, m, g, p) => {
      const x = u * 19 + 0.38,
        y = v * 38 + 0.64;
      const part = pieces[(floor(y) % 38) * 19 + (floor(x) % 19)];
      const d = min(100 * joint(x), 50 * joint(y)) + 0.35 * g;
      const mortar = smooth((3.35 - d) / 1.65),
        bevel = smooth((5.3 - d) / 3.3);
      const a = mix(181 + part[0] + 3 * b + 2 * m + 2 * p, 124 + 5 * g + 6 * p + 6 * b, mortar);
      const h = part[1] * (fract(x) - 0.5) + part[2] * (fract(y) - 0.5);
      out(
        i,
        a,
        a,
        a,
        mix(h + 0.09 * g, -2.5 + 0.23 * p, bevel),
        mix(0.41 + 0.04 * m + 0.09 * part[2], 0.87 + 0.05 * p, mortar),
      );
    };
  });

  add('kawara', 2.4, 0.9, 838, (out, random) => {
    const pieces = Array.from({ length: 90 }, () => [random() * 16 - 8, random() * 2 - 1, random() - 0.5]);
    return (i, u, v, b, m, g, p) => {
      // Broad concave pan with a narrower rolled interlock. The raised nose
      // faces downslope and drops onto the head of the preceding tile.
      const x = 9 * u + 0.19,
        y = 10 * v + 0.57 + 0.02 * cos(tau * x);
      const part = pieces[(floor(y) % 10) * 9 + (floor(x) % 9)];
      const l = joint(x - 0.16),
        roll = (0.5 + 0.5 * cos(tau * l)) ** 4;
      const d = joint(y) * 240,
        side = joint(x) * 266.67;
      const nose = smooth((17 - d) / 15),
        lip = smooth((6 - side) / 5);
      const h =
        37 * roll +
        12 * cos(tau * l) +
        13 * (1 - fract(y)) +
        part[1] * 1.6 -
        9 * nose -
        4 * lip +
        0.44 * m +
        0.2 * g;
      const a = 88 + part[0] + 5 * b + 3 * m + 3 * g + 2 * p - 11 * lip - 9 * nose;
      out(i, a, a, a, h, 0.39 + 0.16 * part[2] + 0.044 * b + 0.05 * m + 0.12 * nose + 0.09 * lip);
    };
  });

  add('slate', 1.82, 0.98, 663, (out, random, noise) => {
    const runoff = noise([30, 0.7, 6], [94, 0.45, 25], [288, 0.31, 61]);
    const pieces = Array.from({ length: 40 }, () => random() * 14 - 7);
    return (i, u, v, b, m, g, p) => {
      const y = 10 * v + 0.41,
        row = floor(y) % 10,
        x = 4 * u + 0.5 * (row % 2) + 0.16;
      const dy = joint(y) * 182 + 0.87 * g,
        dx = joint(x) * 455 + 0.34 * p;
      const end = smooth((4.5 - dx) / 3),
        rim = smooth((6 - dy) / 4);
      const a =
        91 +
        pieces[row * 4 + (floor(x) % 4)] +
        6 * b +
        4 * m +
        6 * g +
        6 * p +
        8 * runoff[i] -
        19 * rim -
        26 * end +
        7 * smooth((0.14 - fract(y)) / 0.11);
      out(
        i,
        a + 1,
        a + 1,
        a,
        5 * (1 - fract(y)) - 2.5 * rim - 3 * end + 0.32 * g + 0.23 * p + 0.29 * m,
        0.76 + 0.056 * b + 0.06 * p + 0.046 * g + 0.09 * rim,
      );
    };
  });

  add('metalRoof', 1.82, 0.83, 834, (out, random, noise) => {
    const drift = noise([17, 0.65, 3], [67, 0.51, 7], [217, 0.31, 19]);
    const buckle = noise([9, 0.76, 5], [19, 0.41, 12], [48, 0.15, 22]);
    const panel = [0, 2, -2, 1];
    return (i, u, v, b, m, g, p) => {
      const x = u * 4 + 0.29,
        d = joint(x) * 455;
      const rib = smooth((10 - d) / 5),
        fold = smooth((5 - d) / 2.8);
      const dirt = smooth((40 - d) / 30) * max(0, 0.59 + b * 0.47 + drift[i] * 0.3) * (1 - rib);
      const a = 126 + panel[floor(x) % 4] + 4 * b + 2 * m + 2 * g + 2 * p + 6 * drift[i] - 13 * dirt;
      // Slight oil canning between the stiffer folded edges.
      const pan = smooth(d / 78) * (3.7 * buckle[i] + 1.6 * cos(tau * x * 2 + 0.9 * b));
      out(
        i,
        a,
        a,
        a,
        22 * rib + 3 * fold + pan + 0.92 * b + 0.24 * drift[i] + 0.052 * g,
        0.43 + 0.046 * drift[i] + 0.028 * m + 0.024 * p + 0.18 * dirt,
      );
    };
  });

  add('flatRoof', 6, 0.98, 853, (out, random, noise) => {
    const pools = noise([5, 0.53, 7], [11, 0.42, 16], [24, 0.19], [51, 0.082], [121, 0.032]);
    return (i, u, v, b, m, g, p) => {
      const level = pools[i] + 0.011 * g;
      const tide = smooth((0.076 - abs(level - 0.41)) / 0.059) + 0.42 * smooth((0.054 - abs(level - 0.54)) / 0.04);
      const dust = smooth((level - 0.31) * 6) * (0.69 + 0.27 * m + 0.16 * g);
      const seam = smooth((0.023 - joint(u * 6 + 0.54)) / 0.012);
      const a = 154 + 7 * b + 6 * m + 4 * g + 4 * p - 8 * tide - 12 * dust - 5 * seam;
      out(
        i,
        a - 11 + 4 * dust,
        a + 2,
        a - 4 - 4 * dust,
        0.31 * g + 0.49 * m + 0.24 * p + 1.7 * seam,
        0.73 + 0.04 * g + 0.06 * m + 0.032 * p + 0.08 * dust + 0.044 * tide,
      );
    };
  });

  add('grass', 3, 0.99, 610, (out, random, noise) => {
    const blade = turf(n, random);
    const straw = noise([6, 0.77], [17, 0.58], [36, 0.35], [75, 0.21]);
    return (i, u, v, b, m, g, p) => {
      const dry = smooth(0.37 + 0.53 * straw[i] + 0.32 * m + 0.24 * g + 0.48 * blade[i]);
      const a = 102 + 13 * b + 13 * m + 10 * g + 8 * p + 47 * blade[i];
      out(
        i,
        a + 47 * dry,
        a + 15 + 17 * dry,
        a * 0.61 + 22 * dry,
        5 * m + 2.6 * g + 1.45 * p + 5 * blade[i],
        0.86 + 0.074 * p + 0.038 * dry + 0.03 * g,
      );
    };
  });

  add('soil', 3, 0.99, 457, (out, random) => {
    const { relief, pigment } = stones(n, random, 0.032, 0.006, 52);
    return (i, u, v, b, m, g, p) => {
      const s = smooth(relief[i] * 4);
      const a = 100 + 14 * b + 14 * m + 13 * g + 11 * p;
      const rock = 130 + pigment[i] + 9 * g + 6 * p;
      out(
        i,
        mix(a + 21, rock + 7, s),
        mix(a, rock, s),
        mix(0.79 * a, rock - 11, s),
        5 * b + 4 * m + 1.7 * g + 1.1 * p + 13 * relief[i],
        0.87 + 0.06 * m + 0.07 * p - 0.14 * s,
      );
    };
  });

  add('sand', 5, 0.98, 884, (out, random, noise) => {
    const ripple = noise([4, 0.64, 3], [11, 0.3, 5], [32, 0.11, 15]);
    const prints = new Float32Array(n * n);
    // Compressed damp sand at the heel and forefoot, soft dry sand on the rim.
    for (let k = 0; k < 8; k++) {
      const x = 0.14 + 0.067 * k + 0.029 * (k % 2) + 0.018 * random();
      const y = 0.12 + 0.078 * k - 0.024 * (k % 2) + 0.02 * random();
      const angle = 0.46 + 0.28 * (k % 2) + 0.17 * random(),
        pressure = 0.3 + 0.7 * random();
      for (let j = floor((y - 0.04) * n); j < (y + 0.04) * n; j++) {
        for (let h = floor((x - 0.04) * n); h < (x + 0.04) * n; h++) {
          const dx = ((h + 0.5) / n - x) * 5000,
            dy = ((j + 0.5) / n - y) * 5000;
          const a = dx * cos(angle) - dy * sin(angle),
            t = dx * sin(angle) + dy * cos(angle);
          const heel = (a / 46) ** 2 + ((t + 79) / 59) ** 2;
          const toe = (a / 55) ** 2 + ((t - 48) / 91) ** 2;
          prints[j * n + h] = pressure * (smooth(1 - heel * 0.71) + 0.87 * smooth(1 - toe * 0.66));
        }
      }
    }
    return (i, u, v, b, m, g, p) => {
      const ridge = sin(tau * (7 * u + 36 * v + 1.18 * ripple[i] + 0.082 * m)) * smooth(0.66 + b);
      const dent = prints[i] * sat(0.84 + 0.21 * m + 0.14 * g);
      const a = 118 + 8 * b + 5 * m + 7 * g + 11 * p + 2.5 * ridge - 9 * dent;
      out(
        i,
        a + 8,
        a,
        a - 9,
        3 * b + 1.6 * m + 0.87 * g + 0.57 * p + 2.9 * ridge - 10 * dent,
        0.84 + 0.055 * b + 0.06 * p + 0.035 * g,
      );
    };
  });

  add('ballast', 2, 0.99, 203, (out, random, noise) => {
    const { relief, pigment } = stones(n, random, 2.4, 0.012, 67);
    const rust = noise([7, 0.8, 3], [16, 0.53, 8], [47, 0.35]);
    return (i, u, v, b, m, g, p) => {
      const oxide = smooth(0.48 + 0.65 * rust[i] + 0.32 * m + 0.19 * g);
      const a = 112 + pigment[i] + 7 * b + 6 * m + 9 * g + 7 * p;
      out(
        i,
        a + 6 + 16 * oxide,
        a - 8 * oxide,
        a - 6 - 19 * oxide,
        28 * relief[i] + 3 * m + 1.2 * g + 0.81 * p,
        0.79 + 0.08 * p + 0.066 * g + 0.063 * oxide,
      );
    };
  });

  add('wood', 1, 0.97, 98, (out, random, noise) => {
    const drift = noise([7, 0.68, 3], [19, 0.35, 5], [42, 0.15, 9]);
    const fiber = noise([142, 0.69, 8], [285, 0.55, 19], [584, 0.43, 42]);
    const splits = noise([315, 0.85, 4], [497, 0.47, 13]);
    const knots = [
      [0.109, 0.385, 0.025, 0.12],
      [0.428, 0.776, 0.033, -0.14],
      [0.913, 0.193, 0.02, 0.07],
    ];
    const planks = [4, -6, 1, -1, 6, -4];
    return (i, u, v, b, m, g, p) => {
      const x = u * 6 + 0.03,
        gap = smooth((2.2 - joint(x) * 166.67) / 1.35);
      let bend = 0,
        heart = 0;
      for (const [kx, ky, r, lean] of knots) {
        const dx = (fract(u - kx + 0.5) - 0.5) / r,
          dy = (fract(v - ky + 0.5) - 0.5) / r;
        const offset = dx + lean * dy + 0.14 * m + 0.055 * g;
        const d = sqrt(offset * offset + 0.32 * dy * dy);
        bend += offset * max(0, 1 - d * 0.34) ** 2 * 3.6;
        heart +=
          smooth((0.89 - d) * 3) * (0.44 + 0.17 * g + 0.26 * m) +
          0.38 * smooth(1 - abs(offset + 0.04) * 7) * smooth(1 - d);
      }
      const plank = planks[floor(x) % 6];
      const phase = 78 * u + 2.1 * drift[i] + 0.075 * m - bend + plank * 0.13 * sin(tau * v + 0.28 * b);
      const ring = (0.5 + 0.5 * cos(tau * phase)) ** 4;
      const split = smooth((splits[i] + 0.14 * g - 0.81) * 6);
      const a =
        136 +
        plank +
        10 * b +
        4 * m +
        5 * g +
        4 * p +
        16 * fiber[i] -
        18 * ring -
        36 * split -
        52 * heart -
        52 * gap;
      out(
        i,
        a + 15 + 3 * m,
        a,
        a - 17 + 6 * b,
        0.32 * fiber[i] - 0.29 * ring - 0.8 * split + 0.1 * p - 2.4 * gap - 0.45 * heart,
        0.77 + 0.071 * fiber[i] + 0.055 * p + 0.11 * gap + 0.08 * split,
      );
    };
  });
  return result;
}

export function buildDetail(size = 512) {
  validate(size);
  const n = size,
    random = rng(919),
    count = n * n;
  const grain = field(n, random, [
    [7, 0.16],
    [17, 0.24],
    [43, 0.38],
    [101, 0.52],
    [217, 0.6],
    [421, 0.66],
  ]);
  const { relief, pigment } = stones(n, random, 0.21, 0.005, 1);
  const leaves = new Float32Array(count);
  for (let j = 0; j < 1250; j++) {
    const x = n * random(),
      y = n * random(),
      a = random() * tau,
      l = n * (0.003 + 0.016 * random());
    stroke(leaves, n, x, y, l * cos(a), l * sin(a), n * (0.001 + 0.003 * random()), random() - 0.43, 0.87, true);
  }
  let sum = 0;
  for (let i = 0; i < count; i++) {
    grain[i] = min(
      0.41,
      max(
        -0.41,
        grain[i] * 0.099 + 0.082 * (2 * random() - 1) + 0.23 * pigment[i] + 0.082 * relief[i] + 0.36 * leaves[i],
      ),
    );
    sum += grain[i];
  }
  // Carry quantization error forward for an exact channel sum. Odd pixel
  // counts cannot average 127.5 bytes, so use exact binary fractions instead.
  const odd = count % 2,
    scale = odd ? 1024 : 255;
  const data = odd ? new Uint16Array(4 * count) : new Uint8Array(4 * count);
  const mean = sum / count;
  let error = 0;
  for (let i = 0; i < count; i++) {
    const f = (0.5 + grain[i] - mean) * scale + error,
      q = round(f);
    error = f - q;
    const value = odd ? THREE.DataUtils.toHalfFloat(q / scale) : q;
    data[4 * i] = data[4 * i + 1] = data[4 * i + 2] = value;
    data[4 * i + 3] = odd ? 0x3c00 : 255;
  }
  const detail = texture(data, n, 'detail');
  detail.userData.tile = 3;
  return detail;
}
