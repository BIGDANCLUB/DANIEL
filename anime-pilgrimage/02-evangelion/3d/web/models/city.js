import * as THREE from 'three';

// Procedural high-rise kit. Metres; x east, y up, z south; ground at y = 0.
//   buildTowerKit()    -> 12 towers { name, height, w, d, tris, parts:[{ geometry, material, slot }] }
//   buildShaftRing(w,d)-> { geometry, material }
// Facades are painted into float buffers (linear albedo, height, roughness, metalness, glass tilt) and
// then packed. The same bay / storey module drives the geometry, so projecting sills, slabs and piers
// are real relief that carries the matching strip of the texture.

const { min, max, abs, floor, ceil, round, sqrt, hypot, sin, cos, PI } = Math;
const clamp = (x, a, b) => min(b, max(a, x));
const mix = (a, b, t) => a + (b - a) * t;
const ease = t => t * t * (3 - 2 * t);
const smooth = (a, b, x) => ease(clamp((x - a) / (b - a), 0, 1));
const N = 1024;

function rng(seed) {
  let s = seed | 0;
  return () => {
    s = (s + 0x6d2b79f5) | 0;
    let n = Math.imul(s ^ (s >>> 15), 1 | s);
    n ^= n + Math.imul(n ^ (n >>> 7), 61 | n);
    return ((n ^ (n >>> 14)) >>> 0) / 4294967296;
  };
}

/* ------------------------------------------------------------------ textures */

// Tileable value noise, sum of [cellsX, cellsY, weight].
function noise(r, layers) {
  const out = new Float32Array(N * N);
  for (const [w, h, k] of layers) {
    const g = new Float32Array(w * h).map(() => k * (2 * r() - 1));
    const xi = new Int32Array(N), xf = new Float32Array(N);
    for (let x = 0; x < N; x++) { const u = (x + 0.5) * w / N; xi[x] = floor(u) % w; xf[x] = ease(u - floor(u)); }
    for (let y = 0, i = 0; y < N; y++) {
      const v = (y + 0.5) * h / N, a = (floor(v) % h) * w, b = ((floor(v) + 1) % h) * w, t = ease(v - floor(v));
      for (let x = 0; x < N; x++, i++) {
        const p = xi[x], q = (p + 1) % w;
        out[i] += mix(mix(g[a + p], g[a + q], xf[x]), mix(g[b + p], g[b + q], xf[x]), t);
      }
    }
  }
  return out;
}

// A square of N texels standing for W x H metres.
class Sheet {
  constructor(W, H, seed) {
    this.W = W; this.H = H; this.r = rng(seed);
    for (const k of ['R', 'G', 'B', 'h', 'ro', 'me', 'tx', 'ty', 'gl', 'em']) this[k] = new Float32Array(N * N);
  }
  // Anti-aliased rectangle in metres (wraps). p: { c, h, ro, me, tx, ty, gl, a }
  rect(x0, y0, x1, y1, p) {
    const sx = N / this.W, sy = N / this.H, a = x0 * sx, b = x1 * sx, c = y0 * sy, d = y1 * sy, al = p.a ?? 1;
    for (let y = floor(c); y < ceil(d); y++) {
      const cy = min(y + 1, d) - max(y, c), row = ((y % N) + N) % N * N;
      if (cy <= 0) continue;
      for (let x = floor(a); x < ceil(b); x++) {
        const t = (min(x + 1, b) - max(x, a)) * cy * al;
        if (t > 0) this.blend(row + ((x % N) + N) % N, t, p);
      }
    }
  }
  disc(cx, cy, r0, r1, p) {
    const s = N / this.W;
    for (let y = floor((cy - r1) * s) - 1; y <= (cy + r1) * s + 1; y++) for (let x = floor((cx - r1) * s) - 1; x <= (cx + r1) * s + 1; x++) {
      const q = hypot((x + 0.5) / s - cx, (y + 0.5) / s - cy), t = clamp((r1 - q) * s + 0.5, 0, 1) * clamp((q - r0) * s + 0.5, 0, 1);
      if (t > 0) this.blend((((y % N) + N) % N) * N + ((x % N) + N) % N, t, p);
    }
  }
  blend(i, t, p) {
    const c = p.c;
    if (c) { this.R[i] += (c[0] - this.R[i]) * t; this.G[i] += (c[1] - this.G[i]) * t; this.B[i] += (c[2] - this.B[i]) * t; }
    if (p.h !== undefined) this.h[i] += (p.h - this.h[i]) * t;
    if (p.ro !== undefined) this.ro[i] += (p.ro - this.ro[i]) * t;
    if (p.me !== undefined) this.me[i] += (p.me - this.me[i]) * t;
    if (p.gl !== undefined) {
      this.gl[i] += (p.gl - this.gl[i]) * t;
      this.tx[i] += ((p.tx || 0) - this.tx[i]) * t; this.ty[i] += ((p.ty || 0) - this.ty[i]) * t;
    }
  }
  // Weathering of everything that is not glass: broad tone, rain streaks, fine grain.
  weather({ tone = 0.05, streak = 0.10, grain = 0.03, warm = 0.02, glassTone = 0.04, y0 = 0, y1 = N } = {}) {
    const r = this.r;
    const A = noise(r, [[3, 4, 0.5], [7, 9, 0.3], [19, 23, 0.2]]);
    const S = noise(r, [[90, 5, 0.45], [210, 9, 0.35], [37, 3, 0.35]]);
    const F = noise(r, [[512, 512, 0.5], [256, 256, 0.5]]);
    for (let i = y0 * N; i < y1 * N; i++) {
      const w = 1 - this.gl[i], s = max(0, S[i] + 0.05);
      const f = mix(1 + glassTone * A[i], (1 + tone * A[i]) * (1 - streak * s * 2.6) * (1 + grain * F[i]), w), k = warm * w * (A[i] + s);
      this.R[i] *= f * (1 + k); this.G[i] *= f; this.B[i] *= f * (1 - k);
      this.ro[i] = clamp(this.ro[i] + w * (0.05 * F[i] + 0.08 * s) + (1 - w) * 0.02 * A[i], 0.08, 0.95);
    }
  }
  pack(name, { slope = 0.6, lamp = false } = {}) {
    const col = new Uint8Array(N * N * 4), nor = new Uint8Array(N * N * 4), orm = new Uint8Array(N * N * 4), em = lamp && new Uint8Array(N * N * 4);
    const { h, W, H } = this, kx = slope * N / W / 2, ky = slope * N / H / 2;
    const enc = v => { v = clamp(v, 0.040, 0.78); return round(255 * (1.055 * v ** (1 / 2.4) - 0.055)); };
    for (let y = 0, i = 0; y < N; y++) {
      const up = ((y + 1) % N) * N, dn = ((y + N - 1) % N) * N, row = y * N;
      for (let x = 0; x < N; x++, i++) {
        const j = i * 4;
        col[j] = enc(this.R[i]); col[j + 1] = enc(this.G[i]); col[j + 2] = enc(this.B[i]); col[j + 3] = 255;
        const nx = clamp(-(h[row + (x + 1) % N] - h[row + (x + N - 1) % N]) * kx, -1.3, 1.3) + this.tx[i];
        const ny = clamp(-(h[up + x] - h[dn + x]) * ky, -1.3, 1.3) + this.ty[i], l = 1 / sqrt(1 + nx * nx + ny * ny);
        nor[j] = round(127.5 + 127.5 * nx * l); nor[j + 1] = round(127.5 + 127.5 * ny * l); nor[j + 2] = round(127.5 + 127.5 * l); nor[j + 3] = 255;
        orm[j] = 255; orm[j + 1] = round(255 * this.ro[i]); orm[j + 2] = round(255 * this.me[i]); orm[j + 3] = 255;
        if (em) { em[j] = round(255 * this.em[i]); em[j + 1] = round(8 * this.em[i]); em[j + 2] = round(6 * this.em[i]); em[j + 3] = 255; }
      }
    }
    const tex = (d, n, srgb) => {
      const t = new THREE.DataTexture(d, N, N, THREE.RGBAFormat, THREE.UnsignedByteType);
      t.name = `city-${name}-${n}`; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      t.wrapS = t.wrapT = THREE.RepeatWrapping; t.generateMipmaps = true;
      t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 8; t.needsUpdate = true;
      return t;
    };
    const rm = tex(orm, 'orm', false);
    const m = new THREE.MeshStandardMaterial({ map: tex(col, 'map', true), normalMap: tex(nor, 'normal', false), roughnessMap: rm, metalnessMap: rm,
      roughness: 1, metalness: 1, vertexColors: true });
    if (em) { m.emissiveMap = tex(em, 'emissive', true); m.emissive.set(0xffffff); m.emissiveIntensity = 1.0; }
    m.name = `city-${name}`;
    return m;
  }
}

const scale = (c, f) => [c[0] * f, c[1] * f, c[2] * f];
const lerp3 = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)];

// Occupancy of one storey: runs of neighbouring panes share a room, hence blind position and lighting.
function rooms(r, count, p) {
  const out = [];
  while (out.length < count) {
    const len = 1 + floor(r() * r() * 9), q = r();
    const room = { drop: q < p.blind ? (r() < 0.45 ? 1 : 0.2 + 0.65 * r()) : 0, tone: 0.75 + 0.5 * r(), lit: r() < p.lit, warm: r() };
    for (let k = 0; k < len && out.length < count; k++)
      out.push(r() < 0.12 ? { ...room, drop: r() < 0.5 ? 0 : r() } : room);
  }
  return out;
}

// One sheet of glass with whatever is seen through it.
function pane(s, x0, y0, x1, y1, g, room) {
  const r = s.r, k = (1 + (room.tone - 1) * (g.vary ?? 1)) * (0.92 + 0.16 * r()), tilt = g.tilt ?? 0.012;
  const p = { c: scale(g.c, k), h: g.h ?? -0.2, ro: clamp(g.ro + (r() - 0.5) * 0.07, 0.08, 0.2), me: clamp(g.me + (r() - 0.5) * 0.14, 0.3, 0.6), gl: 1,
    tx: (r() - 0.5) * 2 * tilt, ty: (r() - 0.5) * 2 * tilt };
  s.rect(x0, y0, x1, y1, p);
  const H = y1 - y0;
  if (room.lit) {                                              // ceiling lights and pale ceiling near the head of the window
    s.rect(x0, y1 - 0.38 * H, x1, y1 - 0.05 * H, { c: lerp3(scale(g.c, 2.1), [0.42, 0.36, 0.25], 0.35 + 0.25 * room.warm), a: 0.75 * (g.vary ?? 1) });
  } else s.rect(x0, y0, x1, y0 + 0.3 * H, { c: scale(g.c, k * 1.3), a: 0.5 });    // desks, sills
  if (room.drop) {                                             // blind or curtain, dulled by the glass in front
    const c = lerp3(lerp3([0.50, 0.49, 0.46], [0.46, 0.41, 0.33], room.warm), g.c, g.veil ?? 0.35);
    s.rect(x0, y1 - H * room.drop, x1, y1, { c: scale(c, 0.85 + 0.2 * r()), me: 0.30, ro: 0.17 });
  }
}

const GLASS = {
  clear: { c: [0.085, 0.098, 0.105], ro: 0.11, me: 0.42 },
  grey: { c: [0.105, 0.112, 0.118], ro: 0.11, me: 0.50 },
  blue: { c: [0.108, 0.160, 0.212], ro: 0.10, me: 0.55, veil: 0.84, tilt: 0.007, vary: 0.45 },
  green: { c: [0.094, 0.117, 0.116], ro: 0.11, me: 0.50, veil: 0.68, tilt: 0.008, vary: 0.65 },
  bronze: { c: [0.092, 0.080, 0.066], ro: 0.12, me: 0.48, veil: 0.74, tilt: 0.009, vary: 0.6 },
};
const ALU = { c: [0.52, 0.53, 0.53], ro: 0.38, me: 0.45 }, DARKALU = { c: [0.085, 0.082, 0.078], ro: 0.42, me: 0.35 };

// Wall in panels with their own tone and open joints.
function panels(s, c, pw, ph, { v = 0.05, ro = 0.6, me = 0, joint = 0.035, jd = 0.03, jc = 0.55, h = 0, oy = 0, x0 = 0, x1 = s.W, y0 = 0, y1 = s.H } = {}) {
  const nx = round((x1 - x0) / pw), ny = round((y1 - y0) / ph), r = s.r;
  pw = (x1 - x0) / nx; ph = (y1 - y0) / ny;
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const f = 1 + (r() - 0.5) * 2 * v, x = x0 + i * pw, y = y0 + j * ph + oy;
    s.rect(x, y, x + pw, y + ph, { c: scale(c, f), h: h, ro: ro + (r() - 0.5) * 0.08, me, gl: 0, tx: (r() - 0.5) * 0.008, ty: (r() - 0.5) * 0.008 });
  }
  if (joint) {
    const p = { c: scale(c, jc), h: h - jd, a: 0.85 };
    for (let i = 0; i < nx; i++) s.rect(x0 + i * pw - joint / 2, y0, x0 + i * pw + joint / 2, y1, p);
    for (let j = 0; j < ny; j++) s.rect(x0, y0 + j * ph + oy - joint / 2, x1, y0 + j * ph + oy + joint / 2, p);
  }
}
// Drips under a sill, strongest at its ends.
function drips(s, x0, x1, y, len, a) {
  const r = s.r;
  for (const x of [x0, x1, x0 + r() * (x1 - x0)]) if (r() < 0.75) {
    const w = 0.08 + 0.12 * r(), L = len * (0.5 + 0.5 * r()), n = 5;
    for (let k = 0; k < n; k++) s.rect(x - w / 2, y - L * (k + 1) / n, x + w / 2, y - L * k / n, { c: [0.16, 0.15, 0.13], a: a * (1 - k / n) * (0.5 + 0.5 * r()) });
  }
}

const FLOORS = 16;
// Each facade: storey height, bay module, painter and the strips that also exist as relief geometry.
//   bands: [[v0, v1, out]] in metres from the storey line;  piers: [everyBays, halfWidth, out]
const FACADES = {
  // cream glazed tile, one window per bay, projecting piers
  cream: { fh: 3.75, bw: 3.6, nb: 16, piers: [1, 0.55, 0.32], paint(s) {
    const { fh, bw, nb } = this, wall = [0.565, 0.49, 0.38];
    panels(s, wall, bw / 2, fh / 2, { v: 0.035, ro: 0.42, joint: 0.03, jc: 0.72 });
    for (let j = 0; j < FLOORS; j++) {
      const rm = rooms(s.r, nb, { blind: 0.5, lit: 0.12 });
      for (let i = 0; i < nb; i++) {
        const x = i * bw, y = j * fh, a = x + 0.72, b = x + bw - 0.72, c = y + 0.92, d = y + 3.05;
        s.rect(a - 0.08, c - 0.12, b + 0.08, c, { c: scale(wall, 1.12), h: 0.05 });
        s.rect(a, c, b, d, { ...DARKALU, h: -0.12, gl: 0 });
        const m = (a + b) / 2;
        pane(s, a + 0.07, c + 0.07, m - 0.035, d - 0.07, GLASS.clear, rm[i]); pane(s, m + 0.035, c + 0.07, b - 0.07, d - 0.07, GLASS.clear, rm[i]);
        drips(s, a, b, c - 0.12, 1.1, 0.16);
      }
    }
    s.weather({ streak: 0.09 });
  } },
  // white tile, paired tall windows, hotel or flats
  white: { fh: 3.6, bw: 3.75, nb: 16, bands: [[-0.16, 0.14, 0.22]], paint(s) {
    const { fh, bw, nb } = this, wall = [0.70, 0.69, 0.655];
    panels(s, wall, bw, fh, { v: 0.03, ro: 0.45, joint: 0.04, jc: 0.7 });
    for (let j = 0; j < FLOORS; j++) {
      const rm = rooms(s.r, nb, { blind: 0.62, lit: 0.10 });
      for (let i = 0; i < nb; i++) for (const o of [0.42, 2.03]) {
        const a = i * bw + o, b = a + 1.30, c = j * fh + 0.62, d = j * fh + 2.95;
        s.rect(a, c, b, d, { ...ALU, c: [0.40, 0.40, 0.39], h: -0.10 });
        pane(s, a + 0.06, c + 0.75, b - 0.06, d - 0.06, GLASS.clear, rm[i]);
        pane(s, a + 0.06, c + 0.06, b - 0.06, c + 0.68, GLASS.grey, { ...rm[i], drop: 0 });
        drips(s, a, b, c, 0.6, 0.13);
      }
    }
    s.weather({ streak: 0.11, warm: 0.03 });
  } },
  // red-brown tile piers with windows and dark spandrels stacked in deep slots
  brown: { fh: 3.75, bw: 3.0, nb: 16, piers: [1, 0.62, 0.45], paint(s) {
    const { fh, bw, nb } = this, wall = [0.250, 0.172, 0.134];
    panels(s, wall, bw / 2, fh / 3, { v: 0.06, ro: 0.46, joint: 0.025, jc: 0.75 });
    for (let j = 0; j < FLOORS; j++) {
      const rm = rooms(s.r, nb, { blind: 0.5, lit: 0.13 });
      for (let i = 0; i < nb; i++) {
        const a = i * bw + 0.72, b = (i + 1) * bw - 0.72, y = j * fh, m = (a + b) / 2;
        s.rect(a, y, b, y + fh, { c: scale([0.15, 0.115, 0.095], 0.9 + 0.2 * s.r()), h: -0.18, ro: 0.4, me: 0.2 });
        s.rect(a, y + 1.02, b, y + 1.12, { c: [0.24, 0.2, 0.17], h: -0.08 });
        pane(s, a + 0.05, y + 1.14, m - 0.03, y + 3.35, GLASS.bronze, rm[i]); pane(s, m + 0.03, y + 1.14, b - 0.05, y + 3.35, GLASS.bronze, rm[i]);
      }
    }
    s.weather({ streak: 0.10, tone: 0.07 });
  } },
  // pale precast spandrels and continuous ribbon windows
  ribbon: { fh: 3.75, bw: 3.0, nb: 20, bands: [[-0.72, 0.88, 0.38]], cont: true, paint(s) {
    const { fh, bw, nb } = this, wall = [0.585, 0.570, 0.53];
    panels(s, wall, bw, fh, { v: 0.06, ro: 0.68, joint: 0.045, jc: 0.6 });
    for (let j = 0; j < FLOORS; j++) {
      const rm = rooms(s.r, nb * 2, { blind: 0.5, lit: 0.16 }), y = j * fh + 0.90, t = j * fh + 3.02;
      s.rect(0, y, s.W, t, { ...ALU, c: [0.33, 0.335, 0.335], h: -0.12 });
      for (let i = 0; i < nb * 2; i++) pane(s, i * 1.5 + 0.045, y + 0.07, i * 1.5 + 1.455, t - 0.07, GLASS.grey, rm[i]);
      for (let i = 0; i < nb; i++) drips(s, i * bw + 0.02, i * bw + 1.5, y, 1.3, 0.15);
      s.rect(0, y - 0.09, s.W, y, { c: scale(wall, 0.82), h: 0.04 });
    }
    s.weather({ streak: 0.15 });
  } },
  // warm grey granite bands, bronze ribbon glazing, column covers
  granite: { fh: 3.9, bw: 3.2, nb: 16, unit: 2, bands: [[-0.80, 0.80, 0.30]], piers: [2, 0.55, 0.55], paint(s) {
    const { fh, bw, nb } = this, wall = [0.355, 0.292, 0.250];
    panels(s, wall, bw / 2, fh / 2, { v: 0.075, ro: 0.36, joint: 0.028, jc: 0.65 });
    for (let j = 0; j < FLOORS; j++) {
      const rm = rooms(s.r, nb * 2, { blind: 0.42, lit: 0.15 }), y = j * fh + 0.82, t = j * fh + 3.08;
      for (let i = 0; i < nb / 2; i++) {
        const a = i * 2 * bw + 0.6, b = (i * 2 + 2) * bw - 0.6, k = 4, w = (b - a) / k;
        s.rect(a, y, b, t, { ...DARKALU, h: -0.15 });
        for (let q = 0; q < k; q++) pane(s, a + q * w + 0.04, y + 0.06, a + (q + 1) * w - 0.04, t - 0.06, GLASS.bronze, rm[i * 4 + q]);
        drips(s, a, b, y, 0.9, 0.13);
      }
    }
    s.weather({ streak: 0.08, tone: 0.06 });
  } },
  // blue-grey unitised curtain wall
  blue: { fh: 4.0, bw: 1.5, nb: 40, piers: [4, 0.09, 0.30], cont: true, paint(s) {
    const { fh, bw, nb } = this;
    for (let j = 0; j < FLOORS; j++) {
      const rm = rooms(s.r, nb, { blind: 0.13, lit: 0.16 }), y = j * fh;
      s.rect(0, y, s.W, y + fh, { ...ALU, c: [0.36, 0.38, 0.39], h: 0 });
      for (let i = 0; i < nb; i++) {
        const x = i * bw;
        pane(s, x + 0.035, y + 1.03, x + bw - 0.035, y + 3.97, { ...GLASS.blue, h: -0.05 }, rm[i]);
        pane(s, x + 0.035, y + 0.03, x + bw - 0.035, y + 0.97, { c: [0.120, 0.165, 0.200], ro: 0.15, me: 0.38, h: -0.05, tilt: 0.008 }, { tone: 1, drop: 0 });
      }
    }
    s.weather({ glassTone: 0.10 });
  } },
  // silver aluminium spandrels, green-grey glass
  silver: { fh: 3.9, bw: 1.6, nb: 40, bands: [[-0.62, 0.62, 0.16]], cont: true, paint(s) {
    const { fh, bw, nb } = this;
    panels(s, [0.47, 0.485, 0.49], bw, fh, { v: 0.045, ro: 0.36, me: 0.35, joint: 0.03, jc: 0.5 });
    for (let j = 0; j < FLOORS; j++) {
      const rm = rooms(s.r, nb, { blind: 0.24, lit: 0.15 }), y = j * fh + 0.66, t = j * fh + 3.24;
      s.rect(0, y, s.W, t, { ...ALU, h: -0.02 });
      for (let i = 0; i < nb; i++) {
        const x = i * bw;
        pane(s, x + 0.04, y + 0.05, x + bw - 0.04, t - 0.05, { ...GLASS.green, h: -0.10 }, rm[i]);
      }
    }
    s.weather({ streak: 0.10, glassTone: 0.08 });
  } },
  // dark bronze curtain wall with close vertical fins
  bronze: { fh: 3.9, bw: 1.5, nb: 40, piers: [2, 0.10, 0.36], paint(s) {
    const { fh, bw, nb } = this;
    for (let j = 0; j < FLOORS; j++) {
      const rm = rooms(s.r, nb, { blind: 0.20, lit: 0.18 }), y = j * fh;
      s.rect(0, y, s.W, y + fh, { c: [0.20, 0.175, 0.145], ro: 0.38, me: 0.45, h: 0 });
      for (let i = 0; i < nb; i++) {
        const x = i * bw;
        pane(s, x + 0.055, y + 1.12, x + bw - 0.055, y + 3.92, { ...GLASS.bronze, h: -0.10 }, rm[i]);
        s.rect(x + 0.055, y + 0.05, x + bw - 0.055, y + 1.04, { c: scale([0.17, 0.148, 0.122], 0.9 + 0.2 * s.r()), ro: 0.34, me: 0.45, h: -0.05, gl: 0.3 });
      }
    }
    s.weather({ glassTone: 0.08 });
  } },
  // deep exposed-concrete frame with large square openings
  precast: { fh: 4.0, bw: 4.0, nb: 14, piers: [1, 0.42, 0.55], bands: [[-0.45, 0.62, 0.42]], paint(s) {
    const { fh, bw, nb } = this, wall = [0.405, 0.390, 0.352];
    panels(s, wall, bw, fh, { v: 0.055, ro: 0.80, joint: 0.04, jc: 0.6, oy: 0 });
    for (let j = 0; j < FLOORS; j++) {
      const rm = rooms(s.r, nb, { blind: 0.45, lit: 0.16 }), y = j * fh + 0.64, t = j * fh + 3.52;
      for (let i = 0; i < nb; i++) {
        const a = i * bw + 0.46, b = (i + 1) * bw - 0.46, w = (b - a) / 3;
        s.rect(a, y, b, t, { ...DARKALU, h: -0.18 });
        for (let q = 0; q < 3; q++) pane(s, a + q * w + 0.045, y + 0.06, a + (q + 1) * w - 0.045, t - 0.06, GLASS.clear, rm[i]);
        drips(s, a, b, y, 1.0, 0.22);
      }
    }
    s.weather({ streak: 0.20, tone: 0.09, warm: 0.03 });
  } },
  // apartment balconies: solid fronts, deep shade, sliding doors, party walls
  balcony: { fh: 3.6, bw: 6.0, nb: 10, bands: [[-0.22, 1.12, 1.15]], piers: [1, 0.20, 1.0], paint(s) {
    const { fh, bw, nb } = this, wall = [0.60, 0.56, 0.49];
    panels(s, wall, bw / 2, fh, { v: 0.03, ro: 0.6, joint: 0.03, jc: 0.7 });
    for (let j = 0; j < FLOORS; j++) for (let i = 0; i < nb; i++) {
      const x = i * bw, y = j * fh, r = s.r, rm = rooms(r, 2, { blind: 0.65, lit: 0.12 });
      s.rect(x + 0.2, y + 1.14, x + bw - 0.2, y + fh - 0.24, { c: scale([0.40, 0.37, 0.325], 0.9 + 0.2 * r()), h: -0.05, ro: 0.7 });
      const o = r() < 0.5 ? 0.45 : 0.7;
      for (const [a, b, q] of [[o, o + 2.5, 0], [o + 3.0, o + 4.6, 1]]) {
        s.rect(x + a, y + 0.1, x + b, y + 2.75, { ...ALU, c: [0.34, 0.34, 0.33], h: -0.12 });
        const m = (a + b) / 2;
        pane(s, x + a + 0.06, y + 0.15, x + m - 0.03, y + 2.69, GLASS.clear, rm[q]); pane(s, x + m + 0.03, y + 0.15, x + b - 0.06, y + 2.69, GLASS.clear, rm[q]);
      }
      // balcony front, a lighter coping and in some flats a tinted glass balustrade
      const f = 1 + (r() - 0.5) * 0.08;
      s.rect(x + 0.02, y - 0.22, x + bw - 0.02, y + 1.12, { c: scale(wall, 1.05 * f), h: 0.02, ro: 0.62, me: 0, gl: 0 });
      s.rect(x + 0.35, y + 0.12, x + bw - 0.35, y + 0.98, { c: scale([0.235, 0.255, 0.245], f), ro: 0.34, me: 0.12, h: -0.02 });
      for (let q = 1; q < 4; q++) s.rect(x + q * bw / 4 - 0.03, y + 0.12, x + q * bw / 4 + 0.03, y + 0.98, { ...ALU, h: 0.02 });
      drips(s, x + 0.1, x + bw - 0.1, y + 0.1, 0.35, 0.25);
    }
    s.weather({ streak: 0.13, warm: 0.03 });
  } },
  // service core: large precast panels, a few slots and louvres
  core: { fh: 3.9, bw: 3.2, nb: 16, paint(s) {
    const { fh, bw, nb } = this, wall = [0.485, 0.468, 0.425], r = s.r;
    panels(s, wall, bw, fh, { v: 0.05, ro: 0.72, joint: 0.06, jc: 0.5, jd: 0.05 });
    for (let j = 0; j < FLOORS; j++) for (let i = 0; i < nb; i++) {
      const x = i * bw, y = j * fh;
      if (i % 8 === 3) {                                       // stair window
        s.rect(x + 1.0, y + 0.7, x + 2.2, y + 3.0, { ...DARKALU, h: -0.12 });
        pane(s, x + 1.06, y + 0.76, x + 2.14, y + 2.94, GLASS.grey, { tone: 1, drop: 0, lit: r() < 0.4, warm: r() });
        drips(s, x + 1.0, x + 2.2, y + 0.7, 0.9, 0.2);
      } else if (i % 8 === 6) {                                // plant louvres
        s.rect(x + 0.5, y + 0.9, x + 2.7, y + 2.7, { c: [0.30, 0.30, 0.285], h: -0.06, ro: 0.5, me: 0.3 });
        for (let k = 0; k < 6; k++) s.rect(x + 0.55, y + 0.97 + k * 0.29, x + 2.65, y + 1.07 + k * 0.29, { c: [0.10, 0.10, 0.095], h: -0.12 });
        drips(s, x + 0.5, x + 2.7, y + 0.9, 1.2, 0.25);
      }
    }
    s.weather({ streak: 0.20, tone: 0.09, warm: 0.03 });
  } },
};

// Atlas strips, each repeating in u: [v0, v1] in metres on a 32 m sheet.
const SV = { deck: [0, 14], louvre: [14.5, 18.5], panel: [19, 23], cooler: [23.5, 27.5], fans: [28, 32] };
const PARAPET = [21.55, 23];
function paintServices() {
  const s = new Sheet(32, 32, 901), r = s.r;
  s.rect(0, 0, 32, 32, { c: [0.40, 0.40, 0.38], ro: 0.8, me: 0, h: 0 });
  // roof deck: waterproofing in sheets with laps, patches, puddle stains
  for (let i = 0; i < 16; i++) for (let j = 0; j < 4; j++) {
    const y = j * 4 - (i % 3), f = 0.93 + 0.14 * r();
    s.rect(i * 2, max(0, y), i * 2 + 2, min(14.2, y + 4), { c: scale([0.375, 0.385, 0.36], f), ro: 0.78 + 0.1 * r() });
  }
  for (let i = 0; i < 16; i++) s.rect(i * 2 - 0.05, 0, i * 2 + 0.05, 14.2, { c: [0.24, 0.245, 0.235], h: 0.02, a: 0.7 });
  for (let k = 0; k < 26; k++) {
    const x = 32 * r(), y = 12 * r(), w = 0.5 + 2.5 * r(), h = 0.4 + 1.6 * r();
    s.rect(x, y, x + w, y + h, { c: scale([0.37, 0.37, 0.35], 0.5 + 0.8 * r()), a: 0.6, ro: 0.6 + 0.3 * r() });
  }
  // louvres
  const [l0, l1] = SV.louvre;
  s.rect(0, l0 - 0.3, 32, l1 + 0.3, { c: [0.42, 0.43, 0.42], ro: 0.45, me: 0.3 });
  for (let y = l0 + 0.15; y < l1 - 0.1; y += 0.25) s.rect(0, y, 32, y + 0.13, { c: [0.13, 0.13, 0.13], h: -0.10, ro: 0.6 });
  for (let i = 0; i < 16; i++) s.rect(i * 2 - 0.07, l0, i * 2 + 0.07, l1, { c: [0.45, 0.46, 0.45], h: 0.03, ro: 0.4, me: 0.3 });
  // profiled metal / concrete panel
  const [p0, p1] = SV.panel;
  panels(s, [0.56, 0.555, 0.525], 2, 4, { v: 0.05, ro: 0.55, me: 0, y0: p0, y1: p1, joint: 0.04 });
  s.rect(4.6, p0, 5.6, p0 + 2.2, { c: [0.30, 0.32, 0.32], h: -0.04, ro: 0.4 });
  s.rect(20.4, p0, 22.3, p0 + 2.4, { c: [0.27, 0.29, 0.30], h: -0.04, ro: 0.4 });
  // cooling-tower casing: fill intake below, plain casing above
  const [c0, c1] = SV.cooler;
  panels(s, [0.58, 0.59, 0.57], 2, 4, { v: 0.05, ro: 0.42, me: 0.1, y0: c0, y1: c1, joint: 0.05 });
  for (let i = 0; i < 8; i++) {
    s.rect(i * 4 + 0.25, c0 + 0.35, i * 4 + 3.75, c0 + 2.3, { c: [0.10, 0.105, 0.10], h: -0.12, ro: 0.7 });
    for (let k = 0; k < 7; k++) s.rect(i * 4 + 0.25, c0 + 0.45 + k * 0.27, i * 4 + 3.75, c0 + 0.55 + k * 0.27, { c: [0.34, 0.35, 0.34], h: -0.03, ro: 0.5 });
  }
  // fan decks, 4 m square
  const [f0] = SV.fans;
  s.rect(0, f0 - 0.25, 32, 32, { c: [0.52, 0.53, 0.51], ro: 0.5, me: 0.1, h: 0 });
  for (let i = 0; i < 8; i++) {
    const x = i * 4 + 2, y = f0 + 2;
    s.disc(x, y, 0, 1.62, { c: [0.50, 0.51, 0.50], h: 0.12, me: 0.3, ro: 0.4 });
    s.disc(x, y, 0, 1.45, { c: [0.075, 0.078, 0.08], h: -0.12, ro: 0.7 });
    for (const q of [0.55, 0.95, 1.3]) s.disc(x, y, q, q + 0.05, { c: [0.32, 0.33, 0.32], h: 0 });
    s.rect(x - 1.45, y - 0.05, x + 1.45, y + 0.05, { c: [0.32, 0.33, 0.32], h: 0 }); s.rect(x - 0.05, y - 1.45, x + 0.05, y + 1.45, { c: [0.32, 0.33, 0.32], h: 0 });
    s.disc(x, y, 0, 0.3, { c: [0.40, 0.41, 0.40], h: 0.03 });
  }
  s.weather({ streak: 0.10, tone: 0.16, grain: 0.05, warm: 0.04 });
  return s.pack('services');
}

const SS = { plate: [0, 8], concrete: [8, 12], plain: [12, 15.4] }, LAMP = [15.75 / 16, 15.75 / 16];
function paintSteel() {
  const s = new Sheet(16, 16, 907), r = s.r, base = [0.150, 0.155, 0.158];
  // armour plates: staggered courses, raised edges, bolts
  for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) {
    const x = i * 4 + (j % 2) * 2, y = j * 2, f = 0.88 + 0.24 * r();
    s.rect(x, y, x + 4, y + 2, { c: scale(base, 0.55), h: -0.05, ro: 0.6, me: 0.4 });
    s.rect(x + 0.05, y + 0.05, x + 3.95, y + 1.95, { c: scale(base, f), h: 0.02, ro: 0.42 + 0.16 * r(), me: 0.55 });
    s.rect(x + 0.28, y + 0.28, x + 3.72, y + 1.72, { c: scale(base, f * 1.07), h: 0.0, ro: 0.46, me: 0.55 });
    for (let k = 0; k < 8; k++) for (const v of [0.16, 1.84]) s.disc((x + 0.25 + k * 0.5) % 16, y + v, 0, 0.055, { c: scale(base, 1.4), h: 0.05 });
  }
  panels(s, [0.44, 0.43, 0.40], 4, 4, { v: 0.05, ro: 0.82, joint: 0.05, jd: 0.03, y0: 8, y1: 12 });
  for (let i = 0; i < 16; i++) s.disc(i + 0.5, 9 + 2 * (i % 2), 0, 0.05, { c: [0.2, 0.2, 0.19], h: -0.03 });
  s.rect(0, 12, 16, 16, { c: [0.27, 0.275, 0.27], ro: 0.52, me: 0.45, h: 0 });
  for (let i = 0; i < 4; i++) s.rect(i * 4 - 0.02, 12, i * 4 + 0.02, 15.4, { c: [0.24, 0.245, 0.25], h: -0.02 });
  s.weather({ streak: 0.16, tone: 0.12, grain: 0.05, warm: 0.05 });
  s.rect(15.5, 15.5, 16, 16, { c: [0.42, 0.042, 0.04], ro: 0.3, me: 0, h: 0 });
  for (let y = N - 32; y < N; y++) for (let x = N - 32; x < N; x++) s.em[y * N + x] = 1;
  return s.pack('steel', { lamp: true });
}

let MAT;
function materials() {
  if (MAT) return MAT;
  MAT = {};
  let k = 0;
  for (const n in FACADES) {
    const f = FACADES[n], s = new Sheet(f.nb * f.bw, FLOORS * f.fh, 101 + 37 * k++);
    f.W = s.W; f.H = s.H;
    f.paint(s);
    MAT[n] = s.pack(n);
  }
  MAT.services = paintServices();
  MAT.steel = paintSteel();
  return MAT;
}

/* ------------------------------------------------------------------ geometry */

class Mesh {
  constructor() { this.p = []; this.n = []; this.t = []; this.c = []; this.i = []; }
  // corners counter-clockwise seen from outside; each [x, y, z, u, v]
  poly(q, col) {
    const [a, b] = q, d = q[2];
    let nx = (b[1] - a[1]) * (d[2] - a[2]) - (b[2] - a[2]) * (d[1] - a[1]), ny = (b[2] - a[2]) * (d[0] - a[0]) - (b[0] - a[0]) * (d[2] - a[2]), nz = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]);
    const l = hypot(nx, ny, nz);
    if (l < 1e-8) return;
    const s = this.p.length / 3;
    for (const v of q) {
      const c = v[5] || col;
      this.p.push(v[0], v[1], v[2]); this.n.push(nx / l, ny / l, nz / l); this.t.push(v[3], v[4]); this.c.push(c[0], c[1], c[2]);
    }
    for (let k = 1; k < q.length - 1; k++) this.i.push(s, s + k, s + k + 1);
  }
  geometry() {
    const g = new THREE.BufferGeometry(), f = (a, n) => new THREE.BufferAttribute(new Float32Array(a), n);
    g.setAttribute('position', f(this.p, 3)); g.setAttribute('normal', f(this.n, 3)); g.setAttribute('uv', f(this.t, 2)); g.setAttribute('color', f(this.c, 3));
    g.setIndex(new THREE.BufferAttribute(this.p.length / 3 > 65535 ? new Uint32Array(this.i) : new Uint16Array(this.i), 1));
    g.computeBoundingBox(); g.computeBoundingSphere();
    return g;
  }
}

// Plans run south side eastwards, then east side northwards, ... : outward normal of an edge (dx,dz) is (-dz, dx).
const rect = (w, d, x = 0, z = 0) => [[x - w / 2, z + d / 2], [x + w / 2, z + d / 2], [x + w / 2, z - d / 2], [x - w / 2, z - d / 2]];
const chamfer = (w, d, c, x = 0, z = 0, cd = c) => { const a = w / 2, b = d / 2;
  return [[-a + c, b], [a - c, b], [a, b - cd], [a, -b + cd], [a - c, -b], [-a + c, -b], [-a, -b + cd], [-a, b - cd]].map(p => [p[0] + x, p[1] + z]); };
const notched = (w, d, c, x = 0, z = 0, e = c) => { const a = w / 2, b = d / 2;
  return [[-a + c, b], [a - c, b], [a - c, b - e], [a, b - e], [a, -b + e], [a - c, -b + e], [a - c, -b], [-a + c, -b], [-a + c, -b + e], [-a, -b + e], [-a, b - e], [-a + c, b - e]].map(p => [p[0] + x, p[1] + z]); };
const rounded = (w, d, r, n = 4, x = 0, z = 0) => { const o = [];
  for (const [sx, sz, a0] of [[1, 1, 90], [1, -1, 0], [-1, -1, -90], [-1, 1, -180]]) for (let k = 0; k <= n; k++) {
    const a = (a0 - 90 * k / n) * PI / 180; o.push([x + sx * (w / 2 - r) + r * cos(a), z + sz * (d / 2 - r) + r * sin(a)]);
  } return o; };
function offset(P, e) {
  const n = P.length;
  return P.map((p, i) => {
    const a = P[(i + n - 1) % n], b = P[(i + 1) % n];
    let ux = p[0] - a[0], uz = p[1] - a[1], vx = b[0] - p[0], vz = b[1] - p[1];
    const lu = hypot(ux, uz), lv = hypot(vx, vz); ux /= lu; uz /= lu; vx /= lv; vz /= lv;
    const k = e / (1 + ux * vx + uz * vz);
    return [p[0] + (-uz - vz) * k, p[1] + (ux + vx) * k];
  });
}

// Waterproofing: bare grey, dark asphalt, green urethane, warm gravel, pale coating.
const DECKS = [[0.86, 0.85, 0.80], [0.52, 0.53, 0.54], [0.60, 0.80, 0.62], [0.88, 0.78, 0.64], [1.12, 1.12, 1.08], [0.66, 0.64, 0.60], [0.72, 0.84, 0.76]];

class Tower {
  constructor(name, w, d, A, B, seed, tint = [1, 1, 1]) {
    Object.assign(this, { name, w, d, A, B, tint, deck: DECKS[seed % DECKS.length] }); this.r = rng(seed); this.m = {};
  }
  mesh(k) { return this.m[k] ??= new Mesh(); }
  // Slight dulling towards the street; weathering, not shading.
  tone(y, t = this.tint) { const f = 0.90 + 0.10 * smooth(2, 40, y); return [t[0] * f, t[1] * f, t[2] * f]; }

  // Storeys of facade k on plan P from y0 (a storey line) for n storeys. o: { sides, bands, piers, tint, v }
  storeys(P, y0, n, k, o = {}) {
    const f = FACADES[k], M = this.mesh(k), L = P.length, tint = o.tint || this.tint, y1 = y0 + n * f.fh;
    const lens = P.map((p, i) => hypot(P[(i + 1) % L][0] - p[0], P[(i + 1) % L][1] - p[1]));
    const bands = o.bands ?? f.bands ?? [], piers = o.piers ?? f.piers;
    const B = bands.map(b => offset(P, b[2]));
    for (let s0 = 0; s0 < n;) {                                // restart the pattern now and then so repeats do not line up
      let s1 = min(n, s0 + 9 + floor(this.r() * 6)); if (n - s1 < 4) s1 = n;
      const ya = y0 + s0 * f.fh, yb = y0 + s1 * f.fh, v0 = floor(this.r() * FLOORS);
      let run = floor(this.r() * f.nb);
      for (let i = 0; i < L; i++) {
        if (o.sides && !o.sides.includes(i)) continue;
        const a = P[i], b = P[(i + 1) % L], len = lens[i], un = f.unit || 1, nb = max(1, round(len / f.bw / un)) * un, u0 = o.smooth ? run : floor(this.r() * f.nb / un) * un, du = o.smooth ? len / f.bw : nb;
        run += o.smooth ? du : 0;
        const U = q => (u0 + q) / f.nb, V = y => (v0 + (y - ya) / f.fh) / FLOORS;
        const ca = this.tone(ya, tint), cb = this.tone(yb, tint);
        M.poly([[a[0], ya, a[1], U(0), V(ya), ca], [b[0], ya, b[1], U(du), V(ya), ca], [b[0], yb, b[1], U(du), V(yb), cb], [a[0], yb, a[1], U(0), V(yb), cb]]);
        bands.forEach((g, q) => {
          const A = B[q][i], C = B[q][(i + 1) % L];
          for (let j = s0; j < s1 + (s1 === n && g[0] < 0 ? 1 : 0); j++) {
            const y = y0 + j * f.fh, t = min(y + g[1], y1 + (o.cap ?? 0)), w = max(y + g[0], y0 - (o.cap ?? 0));
            if (t - w < 0.05) continue;
            const c = this.tone(y, tint), vt = V(t) - 0.0012, vw = V(w) + 0.0012;
            M.poly([[A[0], w, A[1], U(0), vw], [C[0], w, C[1], U(du), vw], [C[0], t, C[1], U(du), vt], [A[0], t, A[1], U(0), vt]], c);
            M.poly([[A[0], t, A[1], U(0), vt - 0.004], [C[0], t, C[1], U(du), vt - 0.004], [b[0], t, b[1], U(du), vt], [a[0], t, a[1], U(0), vt]], c);
            if (o.soffit) M.poly([[a[0], w, a[1], U(0), vw], [b[0], w, b[1], U(du), vw], [C[0], w, C[1], U(du), vw + 0.004], [A[0], w, A[1], U(0), vw + 0.004]], c);
          }
        });
        if (piers && nb > piers[0] && !(o.flat && o.flat.includes(i))) {
          const [every, hw, out] = piers, dx = (b[0] - a[0]) / len, dz = (b[1] - a[1]) / len, st = len / nb, e = hw / f.bw * 0.94;
          const first = nb % every ? floor((nb % every) / 2) || every : every;   // (granite: always a multiple of its two-bay unit)
          for (let q = first; q < nb; q += every) {
            const at = q * st, uc = q;
            const pt = (s, w, y, u) => [a[0] + dx * (at + s) - dz * w, y, a[1] + dz * (at + s) + dx * w, U(uc + u), V(y), y === ya ? ca : cb];
            M.poly([pt(-hw, out, ya, -e), pt(hw, out, ya, e), pt(hw, out, yb, e), pt(-hw, out, yb, -e)]);
            M.poly([pt(hw, out, ya, e * 0.9), pt(hw, 0, ya, e * 0.3), pt(hw, 0, yb, e * 0.3), pt(hw, out, yb, e * 0.9)]);
            M.poly([pt(-hw, 0, ya, -e * 0.3), pt(-hw, out, ya, -e * 0.9), pt(-hw, out, yb, -e * 0.9), pt(-hw, 0, yb, -e * 0.3)]);
            if (s1 === n) M.poly([pt(-hw, out, yb, -e), pt(hw, out, yb, e), pt(hw, 0, yb, e), pt(-hw, 0, yb, -e)]);
          }
        }
      }
      s0 = s1;
    }
    return y1;
  }

  // Vertical strip of an atlas band around plan P, in courses not taller than the band.
  skirt(P, y0, y1, slot, band, { tint = [1, 1, 1], inward = false, sides, u = this.r(), courses = 0 } = {}) {
    const M = this.mesh(slot), T = slot === 'steel' ? 16 : 32, hb = band[1] - band[0] - 0.1, n = courses || max(1, ceil((y1 - y0) / hb - 1e-6)), h = (y1 - y0) / n;
    const v0 = (band[0] + 0.05) / T, v1 = (band[0] + 0.05 + (band === SV.louvre || band === SV.panel || band === SV.cooler ? hb : min(h, hb))) / T;
    for (let i = 0; i < P.length; i++) {
      let a = P[i], b = P[(i + 1) % P.length];
      const len = hypot(b[0] - a[0], b[1] - a[1]);
      if (!sides || sides.includes(i)) for (let j = 0; j < n; j++) {
        const y = y0 + j * h, t = y + h, [p, q] = inward ? [b, a] : [a, b];
        M.poly([[p[0], y, p[1], u, v0], [q[0], y, q[1], u + len / T, v0], [q[0], t, q[1], u + len / T, v1], [p[0], t, p[1], u, v1]], tint);
      }
      u += len / T;
    }
  }
  // Level surface over plan P. The deck strip is mirrored back and forth across z.
  level(P, y, slot = 'services', band = SV.deck, tint = [1, 1, 1], down = false) {
    const M = this.mesh(slot), T = slot === 'steel' ? 16 : 32, hb = band[1] - band[0] - 0.4, uo = this.r();
    let z0 = Infinity, z1 = -Infinity; for (const p of P) { z0 = min(z0, p[1]); z1 = max(z1, p[1]); }
    const convex = P.every((p, i) => { const a = P[(i + 1) % P.length], b = P[(i + 2) % P.length]; return (a[0] - p[0]) * (b[1] - a[1]) - (a[1] - p[1]) * (b[0] - a[0]) < 1e-6; });
    const pieces = convex ? [P] : THREE.ShapeUtils.triangulateShape(P.map(p => new THREE.Vector2(p[0], p[1])), []).map(t => t.map(k => P[k]));
    const clip = (Q, z, keepAbove) => { const o = []; Q.forEach((p, i) => { const b = Q[(i + 1) % Q.length], ip = keepAbove ? p[1] >= z : p[1] <= z, ib = keepAbove ? b[1] >= z : b[1] <= z;
      if (ip) o.push(p); if (ip !== ib) o.push([mix(p[0], b[0], (z - p[1]) / (b[1] - p[1])), z]); }); return o; };
    const n = ceil((z1 - z0) / hb - 1e-6);
    for (let Q of pieces) for (let j = 0; j < n; j++) {
      const a = z0 + j * hb, b = a + hb; let R = n > 1 ? clip(clip(Q, a, true), b, false) : Q;
      R = R.filter((p, i) => { const q = R[(i + 1) % R.length]; return hypot(p[0] - q[0], p[1] - q[1]) > 1e-4; });
      if (R.length < 3) continue;
      let area = 0; R.forEach((p, i) => { const q = R[(i + 1) % R.length]; area += p[0] * q[1] - p[1] * q[0]; });
      if ((area > 0) !== down) R = R.slice().reverse();
      M.poly(R.map(p => { const t = (p[1] - a) / hb; return [p[0], y, p[1], uo + p[0] / T, (band[0] + 0.2 + (j % 2 ? 1 - t : t) * hb) / T]; }), tint);
    }
  }
  // Box with side band and top band.
  box(x, z, w, d, y, h, band = SV.panel, { slot = 'services', tint = [1, 1, 1], top = SV.deck, under = false } = {}) {
    const P = rect(w, d, x, z);
    this.skirt(P, y, y + h, slot, band, { tint });
    this.level(P, y + h, slot, top, tint);
    if (under) this.level(P, y, slot, top, tint, true);
  }
  // Parapet: outer face, coping, inner face, and the roof deck behind it. Returns deck level.
  roof(P, y, { h = 1.3, t = 0.45, k = null, tint = this.tint, deck = this.deck, out = 0.12 } = {}) {
    const O = offset(P, out), I = offset(P, -t), slot = 'services', n = P.length, M = this.mesh(slot), wall = [tint[0] * 1.0, tint[1] * 1.0, tint[2] * 1.0].map(v => min(v, 1.3));
    this.skirt(O, y, y + h, slot, PARAPET, { tint: wall });
    const v = 22.2 / 32;
    for (let i = 0; i < n; i++) {
      const a = O[i], b = O[(i + 1) % n], c = I[(i + 1) % n], d = I[i], L = hypot(b[0] - a[0], b[1] - a[1]) / 32, p = P[i], q = P[(i + 1) % n];
      M.poly([[a[0], y + h, a[1], 0, v], [b[0], y + h, b[1], L, v], [c[0], y + h, c[1], L, v + 0.01], [d[0], y + h, d[1], 0, v + 0.01]], wall);
      M.poly([[p[0], y, p[1], 0, v + 0.01], [q[0], y, q[1], L, v + 0.01], [b[0], y, b[1], L, v], [a[0], y, a[1], 0, v]], wall);
    }
    this.skirt(I, y + 0.05, y + h, slot, PARAPET, { inward: true, tint: [0.9, 0.9, 0.9] });
    this.level(I, y + 0.05, slot, SV.deck, deck);
    return y + 0.05;
  }
  // Row of cooling-tower cells of size c along x (or z).
  coolers(x, z, y, nx, nz, c = 4, h = 3.6) {
    const W = nx * c, D = nz * c, P = rect(W, D, x, z), M = this.mesh('services');
    this.skirt(rect(W - 0.5, D - 0.5, x, z), y, y + 0.7, 'services', SV.louvre);
    this.skirt(P, y + 0.7, y + 0.7 + h, 'services', SV.cooler, { u: 0 });
    const v0 = (SV.fans[0] + 0.03) / 32, v1 = (SV.fans[1] - 0.03) / 32, t = y + 0.7 + h, one = [1, 1, 1];
    for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {
      const a = x - W / 2 + i * c, b = z - D / 2 + j * c, u = floor(this.r() * 8) / 8;
      M.poly([[a, t, b + c, u, v0], [a + c, t, b + c, u + 0.125, v0], [a + c, t, b, u + 0.125, v1], [a, t, b, u, v1]], one);
    }
  }
  tube(x, z, r0, r1, y0, y1, n = 8, { slot = 'steel', band = SS.plain, tint = [1, 1, 1], cap = true } = {}) {
    const M = this.mesh(slot), T = slot === 'steel' ? 16 : 32, v0 = (band[0] + 0.1) / T, v1 = (band[1] - 0.1) / T, s = M.p.length / 3;
    for (let i = 0; i <= n; i++) {
      const a = -2 * PI * i / n, c = cos(a), q = sin(a);
      M.p.push(x + r0 * c, y0, z + r0 * q, x + r1 * c, y1, z + r1 * q); M.n.push(c, 0, q, c, 0, q);
      M.t.push(i / n * 6.28 * r0 / T, v0, i / n * 6.28 * r0 / T, v1); M.c.push(...tint, ...tint);
      if (i < n) { const k = s + 2 * i; M.i.push(k, k + 2, k + 3, k, k + 3, k + 1); }
    }
    if (cap) this.level([...Array(n)].map((_, i) => [x + r1 * cos(-2 * PI * i / n), z + r1 * sin(-2 * PI * i / n)]), y1, slot, band, tint);
  }
  lamp(x, z, y, s = 0.35) {
    const M = this.mesh('steel'), c = [1, 1, 1], P = rect(s * 2, s * 2, x, z), [u, v] = LAMP;
    for (let i = 0; i < 4; i++) { const a = P[i], b = P[(i + 1) % 4]; M.poly([[a[0], y, a[1], u, v], [b[0], y, b[1], u, v], [b[0], y + s * 2, b[1], u, v], [a[0], y + s * 2, a[1], u, v]], c); }
    M.poly(P.map(p => [p[0], y + 2 * s, p[1], u, v]), c);
  }
  mast(x, z, y, h, r = 0.45, lamps = 2) {
    const g = [1.25, 1.25, 1.25];
    this.tube(x, z, r * 1.7, r * 1.4, y, y + h * 0.35, 6, { tint: g }); this.tube(x, z, r, r * 0.7, y + h * 0.35, y + h * 0.7, 6, { tint: g }); this.tube(x, z, r * 0.45, r * 0.2, y + h * 0.7, y + h - 0.6, 5, { tint: g });
    for (const [q, e] of [[0.35, 1.4], [0.7, 0.8]]) if (lamps > 1) { this.lamp(x + r * e, z, y + h * q, 0.28); }
    this.lamp(x, z, y + h - 0.6, 0.3);
  }
  // Unlettered landing circle on a raised deck.
  helipad(x, z, y, R) {
    const n = 24, M = this.mesh('services'), pt = (r, i) => [x + r * cos(-2 * PI * i / n), z + r * sin(-2 * PI * i / n)];
    const vert = (p, h) => [p[0], h, p[1], p[0] / 32, 5 / 32 + (p[1] - z) / 32 * 0.4];
    const white = [1.5, 1.5, 1.5], green = [0.62, 0.86, 0.72], grey = [0.85, 0.85, 0.85];
    for (const [r0, r1, c] of [[0, R * 0.36, green], [R * 0.36, R * 0.43, white], [R * 0.43, R * 0.80, green], [R * 0.80, R * 0.86, white], [R * 0.86, R, grey]])
      for (let i = 0; i < n; i++) {
        const a = pt(r1, i), b = pt(r1, i + 1), q = [vert(a, y), vert(b, y)];
        if (r0) { q.push(vert(pt(r0, i + 1), y), vert(pt(r0, i), y)); } else q.push([x, y, z, x / 32, 5 / 32]);
        M.poly(q, c);
      }
    this.tube(x, z, R, R, y - 0.7, y, n, { slot: 'services', band: SV.panel, cap: false });
    this.level([...Array(n)].map((_, i) => pt(R, i)), y - 0.7, 'services', SV.deck, grey, true);
    for (const a of [45, 135, 225, 315]) { const c = cos(a * PI / 180) * R * 0.62, s = sin(a * PI / 180) * R * 0.62; this.skirt(rect(0.6, 0.6, x + c, z + s), y - 3.2, y - 0.7, 'steel', SS.plain); }
  }
  // Loose rooftop equipment on free cells of a rectangle, keeping clear of listed boxes [x, z, w, d].
  clutter(x, z, w, d, y, keep = [], n = 14) {
    const used = keep.slice(), r = this.r, free = (a, b, c, e) => used.every(q => abs(a - q[0]) > (c + q[2]) / 2 + 0.6 || abs(b - q[1]) > (e + q[3]) / 2 + 0.6);
    for (let k = 0, t = 0; k < n && t < n * 14; t++) {
      const q = r();
      let bw = 1.2 + 2 * r(), bd = 1.2 + 1.6 * r(), h = 0.9 + 1.2 * r();
      if (q < 0.25) { bw = 2.2 + 5 * r(); bd = 0.8; h = 0.7; } else if (q < 0.4) { bd = 3 + 6 * r(); bw = 0.9; h = 0.8; }
      const a = x + (r() - 0.5) * (w - bw - 1.5), b = z + (r() - 0.5) * (d - bd - 1.5);
      if (bw > w - 2 || bd > d - 2 || !free(a, b, bw, bd)) continue;
      used.push([a, b, bw, bd]); k++;
      const g = 0.45 + 0.8 * r();
      if (q > 0.88) this.tube(a, b, bw * 0.42, bw * 0.42, y, y + h + 1, 10, { slot: 'services', band: SV.panel, tint: [g, g, g] });
      else this.box(a, b, bw, bd, y, h, q < 0.4 ? SV.panel : r() < 0.5 ? SV.louvre : SV.panel, { tint: [g, g, g * 0.98] });
    }
  }
  // Facade-cleaning crane.
  crane(x, z, y, dir = 1) {
    this.box(x, z, 2.2, 3, y, 1.7, SS.plain, { slot: 'steel', top: SS.plain, tint: [1.3, 1.3, 1.25] });
    this.box(x + dir * 3, z, 7, 0.5, y + 1.7, 0.5, SS.plain, { slot: 'steel', top: SS.plain, under: true, tint: [1.3, 1.3, 1.25] });
  }
  // Armoured base: notched plan with guide rails in the slots, heavy top rim and sloped shoulder up to plan Q.
  collar(Q, h, slots = 2) {
    const S = this.mesh('steel'), w = this.w - 0.4, d = this.d - 0.4, c = 2.2, sw = 3.0, sd = 1.2, base = chamfer(w - 1.5, d - 1.5, c), P = [], plates = [];
    const rails = [];
    base.forEach((a, i) => {
      const b = base[(i + 1) % 8], L = hypot(b[0] - a[0], b[1] - a[1]), dx = (b[0] - a[0]) / L, dz = (b[1] - a[1]) / L;
      P.push(a);
      if (i % 2) return;
      for (let k = 0; k < slots; k++) {
        const m = L * (k + 0.5) / slots, at = (s, o) => [a[0] + dx * s - dz * o, a[1] + dz * s + dx * o];
        P.push(at(m - sw / 2, 0), at(m - sw / 2, -sd), at(m + sw / 2, -sd), at(m + sw / 2, 0));
        for (const e of [m - L / slots / 2, m]) { const p = e === m ? m + sw / 2 + 0.35 : e + 0.35, q = e === m ? m + L / slots / 2 - 0.35 : m - sw / 2 - 0.35; if (q - p > 1) plates.push([at(p, 0), at(q, 0), at(q - 0.25, 0.5), at(p + 0.25, 0.5)]); }
        for (const e of [-0.75, 0.75]) rails.push([at(m + e, -sd + 0.3), abs(dx) > 0.5]);
      }
    });
    const n = [0.95, 0.96, 0.98];
    this.skirt(P, -6, h - 1.4, 'steel', SS.plate, { tint: n, u: 0 });
    for (const [p, ax] of rails) this.skirt(rect(ax ? 0.4 : 0.6, ax ? 0.6 : 0.4, p[0], p[1]), -6, h - 1.4, 'steel', SS.plain, { tint: [1.25, 1.25, 1.25], courses: 1 });
    const lo = 0.75, hi = h - 1.75, wedge = 0.35;
    for (const [a, b, e, f] of plates) {                       // bevelled armour slabs
      const L = hypot(b[0] - a[0], b[1] - a[1]) / 16, u = floor(this.r() * 4) / 4, v0 = 0.05 / 16, v1 = v0 + (hi - lo) / 16, k = 0.9 + 0.2 * this.r(), c1 = [0.98 * k, k, 1.02 * k], c2 = scale(c1, 0.68);
      S.poly([[f[0], lo + wedge, f[1], u, v0], [e[0], lo + wedge, e[1], u + L, v0], [e[0], hi - wedge, e[1], u + L, v1], [f[0], hi - wedge, f[1], u, v1]], c1);
      const pv = (12.4) / 16, pw = 13 / 16;
      S.poly([[f[0], hi - wedge, f[1], 0, pv], [e[0], hi - wedge, e[1], L, pv], [b[0], hi, b[1], L, pw], [a[0], hi, a[1], 0, pw]], c2);
      S.poly([[a[0], lo, a[1], 0, pv], [b[0], lo, b[1], L, pv], [e[0], lo + wedge, e[1], L, pw], [f[0], lo + wedge, f[1], 0, pw]], c2);
      S.poly([[a[0], lo, a[1], 0, pv], [f[0], lo + wedge, f[1], 0.03, pv], [f[0], hi - wedge, f[1], 0.03, pw], [a[0], hi, a[1], 0, pw]], c2);
      S.poly([[e[0], lo + wedge, e[1], 0, pv], [b[0], lo, b[1], 0.03, pv], [b[0], hi, b[1], 0.03, pw], [e[0], hi - wedge, e[1], 0, pw]], c2);
    }
    const F = rect(this.w - 0.1, this.d - 0.1);                // guide shoe closing the gap to the shaft frame
    this.skirt(F, 0, 0.35, 'steel', SS.plain, { tint: [0.7, 0.72, 0.74] }); this.level(F, 0.35, 'steel', SS.plain, [0.7, 0.72, 0.74]);
    const R = chamfer(w, d, c + 0.15), I = chamfer(w - 1.2, d - 1.2, c - 0.1);
    this.skirt(R, h - 1.4, h - 0.3, 'steel', SS.plain, { tint: [0.8, 0.82, 0.84] });
    this.level(R, h - 1.4, 'steel', SS.plain, [0.8, 0.82, 0.84], true);
    const ring = (A, B, y0, y1, band, t) => A.forEach((a, i) => { const j = (i + 1) % A.length, b = A[j], e = B[j], f = B[i], L = hypot(b[0] - a[0], b[1] - a[1]) / 16, v0 = (band[0] + 0.2) / 16, v1 = v0 + min(band[1] - band[0] - 0.4, max(0.4, hypot(f[0] - a[0], y1 - y0, f[1] - a[1]))) / 16;
      S.poly([[a[0], y0, a[1], 0, v0], [b[0], y0, b[1], L, v0], [e[0], y1, e[1], L, v1], [f[0], y1, f[1], 0, v1]], t); });
    ring(R, I, h - 0.3, h, SS.plain, [1.1, 1.12, 1.14]);
    this.level(I, h, 'steel', SS.concrete, [1, 1, 1]);
    // concrete plinth that carries the facade
    const E = offset(Q, 0.45);
    this.skirt(E, h - 0.05, h + 1.0, 'steel', SS.concrete);
    this.level(E, h + 1.0, 'steel', SS.concrete, [1, 1, 1]);
    return h + 0.4;                                            // storey line sits inside the plinth
  }
  build() {
    const mats = materials(), parts = [];
    let tris = 0, top = 0;
    for (const [slot, key] of [['facade', this.A], ['facade2', this.B], ['services', 'services'], ['steel', 'steel']]) {
      if (!this.m[key] || (slot === 'facade2' && this.B === this.A)) continue;
      const geometry = this.m[key].geometry(); geometry.name = `${this.name}-${slot}`;
      tris += geometry.index.count / 3; top = max(top, geometry.boundingBox.max.y);
      parts.push({ geometry, material: mats[key], slot });
    }
    return { name: this.name, height: round(top * 100) / 100, w: this.w, d: this.d, tris, parts };
  }
}

const fl = (k, n) => FACADES[k].fh * n;

const DESIGNS = [
  // 1  broad civic block in exposed concrete with a set-back attic
  () => { const t = new Tower('concrete-block', 50, 38, 'precast', 'core', 11);
    const P = rect(45, 33), y = t.storeys(P, t.collar(P, 5.5, 3), 10, 'precast'), r = t.roof(P, y, { h: 1.6 });
    const Q = rect(33, 21, -2, 0), y2 = t.storeys(Q, r, 2, 'core'), r2 = t.roof(Q, y2, { h: 1.2 });
    t.coolers(-9, 3, r2, 3, 2, 4); t.box(6, 0, 9, 11, r2, 3.4, SV.louvre); t.clutter(-2, 0, 33, 21, r2, [[-9, 3, 12, 8], [6, 0, 9, 11]], 7);
    t.clutter(0, 0, 44, 32, r, [[-2, 0, 34, 22]], 12); t.mast(10.5, 7, r2, 9, 0.25, 1); return t; },
  // 2  slim apartment slab, balconies on the long sides
  () => { const t = new Tower('balcony-slab', 56, 24, 'balcony', 'core', 12, [1.02, 1.0, 0.97]);
    const P = rect(48, 16), y0 = t.collar(P, 5, 3), n = 15, y = t.storeys(P, y0, n, 'balcony', { sides: [0, 2], soffit: true });
    // end walls thicker than the balconies so that the slabs die into them
    for (const s of [-1, 1]) { const E = rect(1.6, 19.2, s * 24.4, 0), t1 = t.storeys(E, y0, 14, 'core', { tint: [1.12, 1.08, 1.02] }); t.roof(E, t1, { h: y - t1 + 1.2, t: 0.4, tint: [1.12, 1.08, 1.02] }); }
    const r = t.roof(rect(47.1, 16.4), y, { h: 1.2, tint: [1.1, 1.06, 1] });
    for (const x of [-13, 12]) { t.box(x, 0, 8, 7, r, 5.2, SV.panel, { tint: [1.1, 1.06, 1] }); t.box(x + 1, 0, 4, 4, r + 5.2, 1.8, SV.louvre); }
    t.clutter(0, 0, 46, 15, r, [[-13, 0, 8, 7], [12, 0, 8, 7]], 14); t.mast(-13, 0, r + 7, 6, 0.2, 1); return t; },
  // 3  brown terraces stepping back on two sides
  () => { const t = new Tower('brown-terraces', 40, 40, 'brown', 'white', 13);
    const p = [rect(35, 35), rect(29, 29, -3, -3), rect(23, 23, -6, -6)], n = [9, 4, 3]; let y = t.collar(p[0], 5);
    p.forEach((P, i) => { y = t.storeys(P, y, n[i], 'brown'); y = t.roof(P, y, { h: 1.3, tint: [0.52, 0.40, 0.33] }); });
    t.box(-6, -7, 13, 9, y, 4.4, SV.louvre, { tint: [0.8, 0.72, 0.66] }); t.coolers(-6, 1.5, y, 3, 1, 3.6, 2.6); t.clutter(-6, -6, 22, 22, y, [[-6, -7, 13, 9], [-6, 1.5, 11, 4]], 6);
    const g = fl('brown', 9) + 5.4 + 0.05; t.clutter(13, 0, 6, 32, g, [], 6); t.clutter(-4, 14, 24, 5, g, [], 5); t.mast(-9, -9, y + 4.4, 7, 0.25, 1); return t; },
  // 4  ribbon-window office with rounded corners
  () => { const t = new Tower('ribbon-round', 46, 34, 'ribbon', 'core', 14);
    const P = rounded(41, 29, 6, 4), y = t.storeys(P, t.collar(P, 6), 20, 'ribbon', { smooth: true }), r = t.roof(P, y, { h: 1.9, out: 0.38 });
    const C = rect(18, 12, -4, 0), y2 = t.storeys(C, r, 2, 'core'), r2 = t.roof(C, y2, { h: 1 });
    t.helipad(-4, 0, r2 + 3.2, 8.5); t.coolers(11.5, 0, r, 2, 4, 4); t.clutter(0, 0, 36, 24, r, [[-4, 0, 18, 12], [11.5, 0, 8, 16]], 12); t.crane(-16, -6, r, -1); return t; },
  // 5  two offset slabs with a recessed glass link
  () => { const t = new Tower('twin-slab', 48, 42, 'white', 'bronze', 15);
    const A = rect(34, 13.5, -4, 11.2), B = rect(34, 13.5, 4, -11.2), C = rect(20, 9.4, 0, 0), y0 = t.collar(rect(42.6, 36), 6);
    const ya = t.storeys(A, y0, 27, 'white', { sides: [0, 1, 2, 3] }), yb = t.storeys(B, y0, 23, 'white'), yc = t.storeys(C, y0, 23, 'bronze', { sides: [1, 3] });
    const ra = t.roof(A, ya, { h: 1.4, tint: [1.2, 1.18, 1.14] }), rb = t.roof(B, yb, { h: 1.4, tint: [1.2, 1.18, 1.14] }), rc = t.roof(C, yc, { h: 1 });
    t.box(-6, 11.2, 13, 7, ra, 4.6, SV.panel, { tint: [1.2, 1.18, 1.14] }); t.coolers(8, 11.2, ra, 2, 2, 3.6, 2.8); t.coolers(8, -11.2, rb, 3, 2, 3.8); t.box(-7, -11.2, 8, 7, rb, 4, SV.louvre);
    t.clutter(-4, 11.2, 33, 12, ra, [[-6, 11.2, 13, 7], [8, 11.2, 8, 8]], 7); t.clutter(4, -11.2, 33, 12, rb, [[8, -11.2, 12, 8], [-7, -11.2, 8, 7]], 7); t.clutter(0, 0, 19, 9, rc, [], 4);
    t.mast(-6, 11.2, ra + 4.6, 8, 0.3, 1); return t; },
  // 6  cream tiled shaft, chamfered corners, louvred crown
  () => { const t = new Tower('cream-shaft', 38, 38, 'cream', 'core', 16);
    const P = chamfer(33, 33, 3.6), Q = chamfer(28.6, 28.6, 3.4); let y = t.storeys(P, t.collar(P, 6), 26, 'cream');
    y = t.roof(P, y, { h: 1.3, tint: [1.1, 0.98, 0.82] }); y = t.storeys(Q, y, 3, 'cream'); y = t.roof(Q, y, { h: 1.3, tint: [1.1, 0.98, 0.82] });
    t.skirt(chamfer(20, 20, 3), y, y + 6.5, 'services', SV.louvre, { tint: [1.05, 0.98, 0.88] }); const r = t.roof(chamfer(20, 20, 3), y + 6.5, { h: 0.9, tint: [1.1, 0.98, 0.82] });
    t.coolers(-3, 0, r, 2, 3, 4, 2.6); t.clutter(4, 0, 8, 16, r, [], 6); t.clutter(0, 0, 27, 27, y, [[0, 0, 20.6, 20.6]], 9); t.mast(6.5, 5, r, 10, 0.35); return t; },
  // 7  blue glass tower whose top is cut to a slope
  () => { const t = new Tower('glass-slope', 42, 36, 'blue', 'core', 17);
    const P = chamfer(36, 27, 2.1, 0, 1.6), y0 = t.collar(rect(36.6, 30.6), 6.5), y = t.storeys(P, y0, 30, 'blue'), K = rect(20, 6, 0, -12.2), yk = t.storeys(K, y0, 33, 'core', { sides: [1, 2, 3] });
    t.roof(K, yk, { h: 5.4, tint: [1, 0.98, 0.93] });
    t.wedge(P, y, 13.5, 'blue'); t.clutter(0, -12.2, 18, 4.5, yk, [], 4); t.mast(6, -12.2, yk, 12, 0.35); return t; },
  // 8  glass bays held between four concrete corner cores
  () => { const t = new Tower('corner-cores', 44, 44, 'silver', 'core', 18);
    const G = notched(37, 37, 7.6), y0 = t.collar(rect(39.4, 39.4), 7), y = t.storeys(G, y0, 29, 'silver', { sides: [0, 3, 6, 9] }), r = t.roof(rect(35, 35), y, { h: 1.3, tint: [1, 1, 1] });
    let top; for (const [i, a, b] of [[0, 1, 1], [1, 1, -1], [2, -1, -1], [3, -1, 1]]) { const E = rect(8.4, 8.4, a * 15.1, b * 15.1); top = t.storeys(E, y0, 31, 'core', { tint: [1.05, 1.03, 1] }); const q = t.roof(E, top, { h: 1.4, tint: [1.05, 1.03, 1] }); if (i % 2) t.box(a * 15.1, b * 15.1, 4, 4, q, 2.2, SV.louvre); }
    t.box(0, 0, 17, 17, r, 5.5, SV.louvre); t.coolers(-2, 0, r + 5.5, 3, 3, 4, 2.6); t.clutter(0, 0, 20, 34, r, [[0, 0, 17, 17]], 9); t.clutter(0, 0, 34, 20, r, [[0, 0, 20, 34]], 5); t.mast(15.1, 15.1, top, 13, 0.35); return t; },
  // 9  granite tower with a stepped crown
  () => { const t = new Tower('granite-steps', 46, 46, 'granite', 'bronze', 19);
    let y = t.collar(chamfer(41, 41, 3.2), 7); const g = [0.66, 0.54, 0.47];
    for (const [w, c, n] of [[41, 3.2, 29], [35, 3.2, 5], [29, 3.2, 3], [22.6, 3.2, 2]]) { const P = chamfer(w, w, c); y = t.storeys(P, y, n, n === 2 ? 'bronze' : 'granite'); y = t.roof(P, y, { h: 1.5, tint: g }); if (w > 23) t.clutter(0, 0, w - 1.2, w - 1.2, y, [[0, 0, w - 5.4, w - 5.4]], 4); }
    t.box(0, 0, 11, 11, y, 4.2, SV.louvre, { tint: [0.85, 0.78, 0.7] }); t.clutter(0, 0, 21, 21, y, [[0, 0, 11, 11]], 6); t.mast(0, 0, y + 4.2, 13, 0.5); return t; },
  // 10  silver tower, re-entrant corners, glazed screen round the plant
  () => { const t = new Tower('silver-notch', 50, 44, 'silver', 'bronze', 20, [1.02, 1.02, 1.02]);
    const P = notched(45, 39, 6.4), y0 = t.collar(rect(45, 39), 7), F = { bands: [], piers: [2, 0.08, 0.28] }, a = t.storeys(P, y0, 21, 'silver', F);
    t.skirt(offset(P, -0.5), a, a + 5, 'services', SV.louvre, { tint: [0.8, 0.8, 0.8] }); t.roof(P, a - 0.1, { h: 0.5, t: 0.9, out: 0.2 });
    const y = t.storeys(P, a + 5, 22, 'silver', F), r = t.roof(P, y, { h: 1.5, t: 0.5 }), Q = chamfer(30, 24, 3);
    t.level(offset(P, 0.02), a + 5, 'services', SV.panel, [1, 1, 1], true);
    const q = t.storeys(Q, r, 2, 'bronze'), rr = t.roof(Q, q, { h: 1.2 }); t.helipad(-3, 0, rr + 3.2, 10); t.coolers(11, 0, rr, 1, 4, 4, 2.2); t.clutter(0, 0, 44, 25, r, [[0, 0, 30, 24]], 9); t.clutter(-2, 0, 26, 22, rr, [[11, 0, 5, 17]], 5); t.crane(0, 15.5, r); return t; },
  // 11  pale tower in three unequal tiers
  () => { const t = new Tower('three-tier', 56, 48, 'ribbon', 'blue', 21, [1.08, 1.06, 1.02]);
    const g = [1.15, 1.13, 1.07], A = rect(51, 43), B = rect(39, 34, -6, 2.5), C = rect(27, 26, -6, 2.5); let y0 = t.collar(A, 7.5), y = t.storeys(A, y0, 17, 'ribbon'), r = t.roof(A, y, { h: 1.6, tint: g, out: 0.4 });
    t.clutter(17.5, 0, 13, 40, r, [], 8); t.clutter(-6, -18, 30, 6, r, [], 6); t.coolers(18, -10, r, 2, 4, 4);
    y = t.storeys(B, r, 17, 'ribbon'); r = t.roof(B, y, { h: 1.6, tint: g, out: 0.4 }); t.clutter(10.5, 2.5, 5, 30, r, [], 5); t.clutter(-6, -12.4, 26, 3.6, r, [], 3);
    y = t.storeys(C, r, 13, 'blue', { piers: [2, 0.12, 0.42] }); r = t.roof(C, y, { h: 2.2, tint: g, out: 0.42 }); t.box(-6, 2.5, 14, 12, r, 5, SV.louvre); t.coolers(-6, 2.5, r + 5, 3, 2, 4, 2.4); t.clutter(-6, 2.5, 26, 25, r, [[-6, 2.5, 14, 12]], 7); t.mast(3, 11, r, 14, 0.4); return t; },
  // 12  landmark: slabs of different height pin-wheeling round a glazed shaft
  () => { const t = new Tower('pinwheel-landmark', 60, 60, 'precast', 'bronze', 22, [1.22, 1.21, 1.2]);
    const y0 = t.collar(chamfer(54.6, 54.6, 1.5), 9), g = [1.15, 1.13, 1.08], T = [1.22, 1.21, 1.2];
    const S = rect(29, 29), yS = t.storeys(S, y0, 57, 'bronze', { piers: [4, 0.16, 0.5] });
    // each blade covers one side of the shaft and runs past its corner
    [[0, 1, 41, 0], [1, 0, 53, 1], [0, -1, 34, 2], [-1, 0, 47, 3]].forEach(([a, b, n, i]) => {
      const L = 38, D = 12.4, k = 14.55 + D / 2, s = 6.5, P = a ? rect(D, L, a * k, -a * s + 0) : rect(L, D, b * s, b * k);
      const y = t.storeys(P, y0, n, 'precast', { tint: T, piers: n > 45 ? [1, 0.42, 0.55] : [2, 0.42, 0.55] , bands: [], flat: [a ? (a > 0 ? 3 : 1) : (b > 0 ? 2 : 0)] });
      const r = t.roof(P, y, { h: 2.4, tint: g, out: 0.6, t: 0.6 }), [cx, cz] = a ? [a * k, -a * s] : [b * s, b * k];
      if (a) { t.box(cx, cz - 6, 7, 11, r, 4, SV.louvre); t.coolers(cx, cz + 8, r, 2, 3, 3.6, 2.8); } else { t.box(cx - 6, cz, 11, 7, r, 4, SV.louvre); t.coolers(cx + 8, cz, r, 3, 2, 3.6, 2.8); }
    });
    const r = t.roof(S, yS, { h: 2.6, tint: [0.62, 0.55, 0.47], out: 0.55, t: 0.7 }); t.box(0, 0, 15, 15, r, 5, SV.louvre, { tint: [0.8, 0.74, 0.66] }); t.clutter(0, 0, 27, 27, r, [[0, 0, 15, 15]], 8);
    t.mast(-3, 3, r + 5, 13.2, 0.7); return t; },
];

// Sloping glazed top: plan P from y, falling from +rise at its north edge to zero at the south edge.
Tower.prototype.wedge = function (P, y, rise, k) {
  const f = FACADES[k], M = this.mesh(k), z0 = max(...P.map(p => p[1])), z1 = min(...P.map(p => p[1])), hz = z => y + 1.2 + rise * (z0 - z) / (z0 - z1), n = P.length;
  P.forEach((a, i) => { const b = P[(i + 1) % n], nb = max(1, round(hypot(b[0] - a[0], b[1] - a[1]) / f.bw)) / f.nb, V = h => (h - y) / f.H, c = this.tint, ha = hz(a[1]), hb = hz(b[1]);
    M.poly([[a[0], y, a[1], 0, 0], [b[0], y, b[1], nb, 0], [b[0], hb, b[1], nb, V(hb)], [a[0], ha, a[1], 0, V(ha)]], c); });
  const s = hypot(1, rise / (z0 - z1));
  const D = this.mesh('steel'), cut = [z0], m = ceil((z0 - z1) * s / 3); for (let j = 1; j <= m; j++) cut.push(z0 + (z1 - z0) * j / m);
  const wide = z => { const xs = []; P.forEach((a, i) => { const b = P[(i + 1) % n]; if ((a[1] - z) * (b[1] - z) <= 0) { if (a[1] === b[1]) xs.push(a[0], b[0]); else xs.push(mix(a[0], b[0], (z - a[1]) / (b[1] - a[1]))); } }); return [min(...xs), max(...xs)]; };
  const zs = [...new Set([...cut, ...P.map(p => p[1])])].sort((a, b) => b - a);
  for (let j = 0; j + 1 < zs.length; j++) {
    const a = zs[j], b = zs[j + 1]; if (a - b < 1e-6) continue;
    const c = (z0 - (a + b) / 2) * m / (z0 - z1), k0 = floor(c), V = z => { const t = clamp((z0 - z) * m / (z0 - z1) - k0, 0, 1); return (12.05 + 3 * t) / 16; }, A = wide(a), B = wide(b);
    D.poly([[A[0], hz(a), a, A[0] / 16, V(a)], [A[1], hz(a), a, A[1] / 16, V(a)], [B[1], hz(b), b, B[1] / 16, V(b)], [B[0], hz(b), b, B[0] / 16, V(b)]], scale([0.80, 0.84, 0.88], 0.92 + 0.16 * this.r()));
  }
};

export function buildTowerKit() {
  materials();
  return DESIGNS.map(f => f().build());
}

export function buildShaftRing(w, d) {
  const t = new Tower('shaft-ring', w, d, 'steel', 'steel', 5), S = t.mesh('steel');
  // profile from the opening outwards: [distance from opening, height, band]
  const prof = [[0, -0.5], [0, 0.6], [0.7, 0.6], [0.7, 0.5], [2.1, 0.5], [2.1, 0.56], [2.4, 0.56], [2.5, 0.42], [2.5, -0.5]];
  const band = [SS.plain, SS.plain, SS.plain, SS.concrete, SS.plain, SS.plain, SS.plain, SS.concrete];
  let run = 0;
  for (let k = 0; k < band.length; k++) {
    const [o0, y0] = prof[k], [o1, y1] = prof[k + 1], A = rect(w + 2 * o0, d + 2 * o0), B = rect(w + 2 * o1, d + 2 * o1), v0 = (band[k][0] + 0.3) / 16, v1 = v0 + hypot(o1 - o0, y1 - y0) / 16;
    const tint = band[k] === SS.plain ? [0.75, 0.77, 0.79] : [1, 1, 1];
    for (let i = 0; i < 4; i++) {
      const a = A[i], b = A[(i + 1) % 4], c = B[(i + 1) % 4], e = B[i], L = hypot(c[0] - e[0], c[1] - e[1]) / 16, m = (o1 - o0) / 16;
      S.poly([[a[0], y0, a[1], m, v0], [e[0], y1, e[1], 0, v1], [c[0], y1, c[1], L, v1], [b[0], y0, b[1], L - m, v0]], tint);
    }
    run += hypot(o1 - o0, y1 - y0);
  }
  const geometry = S.geometry(); geometry.name = 'shaft-ring';
  return { geometry, material: materials().steel };
}
