import * as THREE from 'three';
import { JAPAN } from './japan.js';
import { buildTimeline } from './timeline.js';
import { buildGym } from './models/gym.js';
import { buildCrossing } from './models/crossing.js';
import { buildCar } from './models/train.js';
import { buildStreet } from './models/street.js';
import { buildCars } from './models/cars.js';
import { buildTreeKit } from './models/vegetation.js';
import { buildSurfaces, buildDetail } from './models/surfaces.js';
import { CURV, SKY_GLSL, SUN_POWER, SUN_COLOR, sunDir, makeSky, makeSun, fitSun, patch, jitter, detailTex, Film } from './look.js';

const [W, H] = (new URLSearchParams(location.search).get('size') || '1080x1920').split('x').map(Number), BUILD = '/build/';
const CROSSING = { x: 1098.2, z: 378.6 };   // rail x road, from GSI vector data
const Q = new URLSearchParams(location.search);
const SCALE = Number(Q.get('scale') || 1);   // <1 = quick preview
const SUB = Number(Q.get('sub') || 4);       // sub-frames averaged per frame (anti-aliasing, soft shadows, motion blur)
const SHUTTER = Number(Q.get('shutter') || 0);   // seconds the virtual shutter is open (0 = still picture)
const LAYER = Q.get('layer') || '';                // 'ui': only titles, pins and pictures on transparent ground; '3d': only the map
const EXPOSURE = Number(Q.get('exp') || 1.5);

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(Math.round(W * SCALE), Math.round(H * SCALE), false);
canvas.style.width = W + 'px'; canvas.style.height = H + 'px';
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;      // the film pass encodes the picture itself
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.BasicShadowMap; renderer.shadowMap.autoUpdate = false;
renderer.info.autoReset = false;
const film = new Film(renderer, canvas.width, canvas.height);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, W / H, 5, 400000);
const rad = d => d * Math.PI / 180;
const suns = makeSun(SCALE < 0.75 ? 2048 : 4096); for (const l of suns) scene.add(l, l.target);
const std = o => new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0, ...o });
{ // sky light (image-based), from the same sky model as the picture
  const s = new THREE.Scene(); s.add(makeSky({ clouds: true, ground: true, sat: 0.55 })); const g = new THREE.PMREMGenerator(renderer);
  scene.environment = g.fromScene(s, 0, 1, 1000).texture; scene.environmentIntensity = 1.0;
}

// ---------------------------------------------------------------- terrain
const patches = {};   // name -> {meta, heights}
function sampleGrid(p, x, z) {
  const m = p.meta, [x0, z0, x1, z1] = m.rect;
  let fx = (x - x0) / (x1 - x0) * (m.gw - 1), fz = (z - z0) / (z1 - z0) * (m.gh - 1);
  fx = Math.min(Math.max(fx, 0), m.gw - 1.001); fz = Math.min(Math.max(fz, 0), m.gh - 1.001);
  const ix = Math.floor(fx), iz = Math.floor(fz), ax = fx - ix, az = fz - iz, h = p.heights, w = m.gw;
  return h[iz * w + ix] * (1 - ax) * (1 - az) + h[iz * w + ix + 1] * ax * (1 - az) + h[(iz + 1) * w + ix] * (1 - ax) * az + h[(iz + 1) * w + ix + 1] * ax * az;
}
const order = ['sv_cross', 'sv_gym', 'akiba', 'strip', 'mid', 'ring', 'far'];
function groundHeight(x, z) {
  for (const n of order) {
    const p = patches[n]; if (!p) continue;
    const r = p.meta.rect;
    if (x >= r[0] && x <= r[2] && z >= r[1] && z <= r[3]) return sampleGrid(p, x, z);
  }
  return 0;
}

const texLoader = new THREE.TextureLoader();
function loadTex(url) {
  return new Promise((res, rej) => texLoader.load(url, t => {
    t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 2; t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; res(t);
  }, undefined, rej));
}

// Under the hand-made street surfaces the photo terrain is drawn half a metre lower, so it cannot poke through them.
let street, paved;                     // paved: 0.5 m cells covered by street surfaces, around the crossing
const PV = { r: 100, n: 400 };
function buildStreetFirst() {
  const y0 = enoden.at(enoden.nearest(CROSSING.x, CROSSING.z)).y; paved = new Uint8Array(PV.n * PV.n);
  street = buildStreet((x, z) => groundHeight(CROSSING.x + x, CROSSING.z + z) - y0);
  street.traverse(m => {
    if (!m.isMesh || !/asphalt|concrete/.test(m.userData.slot)) return;
    const p = m.geometry.attributes.position, I = m.geometry.index, n = I ? I.count : p.count, g = (k, c) => (I ? I.getX(k) : k);
    for (let k = 0; k < n; k += 3) {
      const [a, b, c] = [0, 1, 2].map(q => { const i = g(k + q); return [p.getX(i), p.getZ(i)]; }), D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); if (Math.abs(D) < 1e-4) continue;
      const lo = q => Math.max(0, Math.floor((Math.min(a[q], b[q], c[q]) + PV.r) * 2)), hi = q => Math.min(PV.n - 1, Math.ceil((Math.max(a[q], b[q], c[q]) + PV.r) * 2));
      for (let j = lo(1); j <= hi(1); j++) for (let i = lo(0); i <= hi(0); i++) {
        const x = (i + .5) / 2 - PV.r, z = (j + .5) / 2 - PV.r, u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (z - a[1])) / D, v = ((b[0] - a[0]) * (z - a[1]) - (x - a[0]) * (b[1] - a[1])) / D;
        if (u >= 0 && v >= 0 && u + v <= 1) paved[j * PV.n + i] = 1;
      }
    }
  });
}
function sink(x, z) {
  const at = (a, b) => { const i = Math.floor((a - CROSSING.x + PV.r) * 2), j = Math.floor((b - CROSSING.z + PV.r) * 2); return i >= 0 && j >= 0 && i < PV.n && j < PV.n && paved[j * PV.n + i]; };
  return at(x, z) && at(x + .6, z) && at(x - .6, z) && at(x, z + .6) && at(x, z - .6) ? 0.5 : at(x, z) ? 0.12 : 0;
}
// The 5 m elevation grid has bumps on the track bed; ease it to the smoothed track level near the crossing.
function levelTrackBed(p) {
  const m = p.meta, [x0, z0, x1, z1] = m.rect, dx = (x1 - x0) / (m.gw - 1), dz = (z1 - z0) / (m.gh - 1);
  for (let j = Math.floor((CROSSING.z - 160 - z0) / dz); j <= (CROSSING.z + 160 - z0) / dz; j++)
    for (let i = Math.floor((CROSSING.x - 450 - x0) / dx); i <= (CROSSING.x + 450 - x0) / dx; i++) {
      const x = x0 + i * dx, z = z0 + j * dz, t = enoden.at(enoden.project(x, z)), d = Math.hypot(t.x - x, t.z - z);
      const k = Math.min(Math.max((d - 6) / 9, 0), 1), e = k * k * (3 - 2 * k), side = Math.min(1, (450 - Math.abs(x - CROSSING.x)) / 40);
      const q = j * m.gw + i; p.heights[q] += (t.y - p.heights[q]) * (1 - e) * Math.max(side, 0);
    }
}
async function buildPatch(meta, all) {
  const heights = new Float32Array(await (await fetch(BUILD + meta.heights)).arrayBuffer());
  const p = patches[meta.name] = { meta, heights };
  if (meta.name === 'sv_cross') { levelTrackBed(p); buildStreetFirst(); }
  const step0 = (meta.rect[2] - meta.rect[0]) / (meta.gw - 1);
  // lower-priority patches are cut away under higher-priority ones (inset so borders overlap)
  const rects = all.filter(o => o.prio > meta.prio).map(o => {
    const ins = o.survey ? 0.5 : step0 * 2.5;
    return new THREE.Vector4(o.rect[0] + ins, o.rect[1] + ins, o.rect[2] - ins, o.rect[3] - ins);
  });
  const cells = [];                     // split photo sheets into tiles so that only what the camera sees is drawn
  for (const ch of meta.chunks) { const [a, b, c, d] = ch.rect, S = meta.prio >= 4 ? 125 : meta.prio >= 3 ? 420 : 1e9, n = Math.max(1, Math.round((c - a) / S)), m = Math.max(1, Math.round((d - b) / S));
    for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) cells.push({ ch, rect: [a + (c - a) * i / n, b + (d - b) * j / m, a + (c - a) * (i + 1) / n, b + (d - b) * (j + 1) / m] }); }
  for (const { ch, rect } of cells) {
    const [x0, z0, x1, z1] = rect, [u0, v0, u1, v1] = ch.rect, far = meta.prio >= 4 && Math.hypot((x0 + x1) / 2 - CROSSING.x, (z0 + z1) / 2 - CROSSING.z) > 330 ? 2 : 1, step = step0 * far;
    const nx = Math.max(1, Math.round((x1 - x0) / step)), nz = Math.max(1, Math.round((z1 - z0) / step));
    const pos = new Float32Array((nx + 1) * (nz + 1) * 3), uv = new Float32Array((nx + 1) * (nz + 1) * 2);
    let k = 0, u = 0;
    for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) {
      const x = x0 + (x1 - x0) * i / nx, z = z0 + (z1 - z0) * j / nz;
      pos[k++] = x; pos[k++] = sampleGrid(p, x, z) - (meta.name === 'sv_cross' ? sink(x, z) : 0); pos[k++] = z;
      uv[u++] = (x - u0) / (u1 - u0); uv[u++] = 1 - (z - v0) / (v1 - v0);
    }
    const idx = new Uint32Array(nx * nz * 6); let q = 0;
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
      const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1;
      idx[q++] = a; idx[q++] = c; idx[q++] = b; idx[q++] = b; idx[q++] = c; idx[q++] = d;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    g.setIndex(new THREE.BufferAttribute(idx, 1));
    g.computeVertexNormals();
    g.computeBoundingSphere();
    ch.mat ??= (async () => patch(std({ map: await loadTex(BUILD + ch.tex), envMapIntensity: 0.9 }), { rects, sea: meta.prio <= 1, grade: GRADE[meta.name] || GRADE.gsi, detail: meta.prio >= 3 }))();
    const mesh = new THREE.Mesh(g, await ch.mat);
    mesh.receiveShadow = true; mesh.castShadow = meta.prio >= 3; mesh.userData.prio = meta.prio;
    scene.add(mesh);
  }
}
// photo -> albedo: contrast and colour matched by eye between the national photo and the paler survey photo
const GRADE = { gsi: { sat: 1.12, con: 1.05, gain: 1.0 }, mid: { sat: 1.38, con: 1.12, gain: 1.16 }, ring: { sat: 1.38, con: 1.12, gain: 1.16 }, far: { sat: 0.72, con: 0.92, gain: 1.45 }, sv_cross: { sat: 1.42, con: 1.38, gain: 0.62 }, sv_gym: { sat: 1.42, con: 1.38, gain: 0.62 } };

// ---------------------------------------------------------------- materials, buildings
const slots = {};
function buildMaterials() {
  const S = buildSurfaces({ size: 1024 }); detailTex.value = buildDetail(512); detailTex.value.anisotropy = 1;
  const keep = { asphalt: 1, roadPaint: 1, concrete: 1, plaster: 1, siding: 1, wallTile: 1, kawara: 1, slate: 1, metalRoof: 1, flatRoof: 1, wood: 1 };
  for (const [n, q] of Object.entries(S)) {
    if (!keep[n]) continue;
    for (const k of ['map', 'normalMap', 'roughnessMap']) if (q[k]) { q[k] = q[k].clone(); q[k].anisotropy = k === 'map' ? 2 : 1; q[k].repeat.setScalar(1 / q.tile); q[k].needsUpdate = true; }
    slots[n] = { map: q.map, normalMap: q.normalMap, roughnessMap: q.roughnessMap, roughness: q.roughness ?? 1, metalness: q.metalness ?? 0, ...(n === 'asphalt' ? { tone: [0.90, 0.95, 1.02] } : {}) };
  }
  Object.assign(slots, { glass: { roughness: 0.06, metalness: 0, envMapIntensity: 1.6 }, frame: { roughness: 0.42, metalness: 0.35 }, metal: { roughness: 0.45, metalness: 0.45 }, dark: { roughness: 0.9 } });
}
const slotMat = {};
const material = (slot, gain = 1) => slotMat[slot + gain] ??= patch(std({ ...Object.fromEntries(Object.entries(slots[slot]).filter(([k]) => k !== 'tone')), vertexColors: true, color: new THREE.Color(...(slots[slot].tone || [1, 1, 1])).multiplyScalar(gain), side: THREE.FrontSide }), { vary: /plaster|siding|concrete|kawara|slate|metalRoof/.test(slot) });
const city = [];
async function buildCity() {
  const [meta, buf] = await Promise.all([fetch(BUILD + 'city.json').then(r => r.json()), fetch(BUILD + 'city.bin').then(r => r.arrayBuffer())]);
  for (const m of meta) {
    let o = m.off; const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(buf, o, m.nv * 3), 3)); o += m.nv * 12;
    g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(buf, o, m.nv * 2), 2)); o += m.nv * 8;
    g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(buf, o, m.nv * 4), 4, true)); o += m.nv * 4;
    g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(buf, o, m.nv * 4), 4, true)); o += m.nv * 4;
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(buf, o, m.ni), 1)); g.computeBoundingSphere();
    const mesh = new THREE.Mesh(g, material(m.slot, 4)); mesh.castShadow = mesh.receiveShadow = true; mesh.userData = { c: new THREE.Vector3(...m.c), lod: m.lod, slot: m.slot }; city.push(mesh); scene.add(mesh);
  }
}

// ---------------------------------------------------------------- plants: measured canopy tops (or canopy read from the photo) -> instanced trees
const groves = [], TREES = [], CELLT = 62.5;
function buildTrees(lists) {
  const kit = Object.fromEntries(buildTreeKit().species.map(s => [s.name, s])), rnd = (x, z, k) => { const v = Math.sin(x * 12.9898 + z * 78.233 + k * 37.719) * 43758.5453; return v - Math.floor(v); };
  for (const s of Object.values(kit)) for (const l of s.lods) for (const p of l.parts) if (!p.material.userData.done) { p.material.userData.done = 1; p.material.envMapIntensity = 0.9; patch(p.material, { leaf: p.material.alphaTest > 0 }); }
  const cells = new Map(), lin = v => Math.pow(v / 255, 2.2);
  for (const { trees, est } of lists) for (const [x, z, y, h, r, R, G, B] of trees) {
    if (Math.abs(x - CROSSING.x) < 90 && z - CROSSING.z > -7 && z - CROSSING.z < 60) continue;                          // road, rails and sea wall: signs and poles, not trees
    const a = rnd(x, z, 1), warm = R - G, coast = z > 250 && x > 200 || est && z > -700 && x < -900;
    let sp = h < 2.4 ? (a < 0.3 ? 'grassTuft' : 'shrub') : warm > 14 && h > 3.5 ? (a < .7 ? 'cherry' : 'ginkgo') : coast && h > 4 && a < 0.35 ? 'pine' : a < 0.62 ? 'camphor' : 'chinquapin';
    const key = Math.floor(x / CELLT) + '_' + Math.floor(z / CELLT); let c = cells.get(key); if (!c) cells.set(key, c = { c: new THREE.Vector3((Math.floor(x / CELLT) + .5) * CELLT, y, (Math.floor(z / CELLT) + .5) * CELLT), by: {}, est });
    // tint: pull the kit's leaf colour towards the measured canopy colour
    const l = (lin(R) + lin(G) + lin(B)) / 3 + 1e-3, k = Math.min(Math.max(l / 0.10, 0.55), 1.5) * (0.68 + 0.26 * rnd(x, z, 5));
    const mix = (v, q) => (1 + (v / l - q) * 0.7) * k, col = sp === 'cherry' || sp === 'ginkgo' ? [k * .95, k * .85, k * .8] : [mix(lin(R), .82) * 1.05, mix(lin(G), 1.2) * 0.66, mix(lin(B), .75) * 0.9];
    TREES.push([x, y, z, h, 2 * r / h]); (c.by[sp] ??= []).push([x, y, z, h, Math.min(Math.max(2 * r / (kit[sp].width * h), 0.7), 1.7), rnd(x, z, 2) * 6.283, col]);
  }
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), S = new THREE.Vector3(), K = new THREE.Color();
  for (const c of cells.values()) {
    const lods = [0, 1, 2].map(() => []);
    for (const [sp, list] of Object.entries(c.by)) kit[sp].lods.forEach((l, i) => l.parts.forEach(p => {
      const m = new THREE.InstancedMesh(p.geometry, p.material, list.length);
      list.forEach(([x, y, z, h, w, a, col], j) => { m.setMatrixAt(j, M.compose(P.set(x, y - 0.12, z), q.setFromAxisAngle(up, a), S.set(h * w, h * 1.04, h * w))); m.setColorAt(j, p.material.alphaTest > 0 ? K.setRGB(...col) : K.setRGB(1, 1, 1)); });
      m.castShadow = m.receiveShadow = true; m.visible = false; m.computeBoundingSphere(); lods[Math.min(i, 2)].push(m); scene.add(m);
    }));
    groves.push({ c: c.c, lods, est: c.est });
  }
}

// ---------------------------------------------------------------- cars: parked and driving along the coast road
let cars = null;
function buildTraffic(sc) {
  const kit = buildCars(), paints = [0xf2f2ee, 0xf2f2ee, 0x1b1d20, 0x9da2a6, 0x5b6066, 0x23344f, 0x7b1f1c, 0xd8cdb4, 0x3d4a44];
  cars = { kit: Object.fromEntries(kit.map(k => [k.name, k])), list: [], group: new THREE.Group() }; scene.add(cars.group);
  for (const k of kit) for (const p of k.parts) patch(p.material);
  const names = ['kei', 'compact', 'minivan', 'suv', 'sedan', 'kei', 'compact', 'keiTruck', 'van', 'minivan'], R = i => { const v = Math.sin(i * 91.7 + 3.1) * 43758.5453; return v - Math.floor(v); };
  // two lanes, offset from the rail line (measured on the photo: the carriageway runs parallel to the track, seaward side)
  for (let i = 0; i < 44; i++) cars.list.push({ name: names[Math.floor(R(i) * names.length)], paint: paints[Math.floor(R(i + 50) * paints.length)], lane: i % 2 ? 1 : -1, s: (i >> 1) * 38 + R(i + 9) * 20 - 420, v: 10.5 + R(i + 3) * 0.2 });
  if (!kit.length) { cars = null; return; }
  for (const c of cars.list) { const g = c.obj = new THREE.Group(); for (const p of cars.kit[c.name].parts) { let m = p.material; if (p.paint) { m = p.material.clone(); m.color.set(c.paint); patch(m); } const q = new THREE.Mesh(p.geometry, m); q.castShadow = q.receiveShadow = true; g.add(q); } cars.group.add(g); }
}
function placeCars(t) {
  if (!cars) return; const s0 = enoden.nearest(CROSSING.x, CROSSING.z), a0 = enoden.at(s0), a1 = enoden.at(s0 + 20), sg = Math.sign(a1.x - a0.x);
  for (const c of cars.list) {
    const L = 836; let s = c.s + c.lane * c.v * t; s = ((s + L / 2) % L + L) % L - L / 2;
    const p = enoden.at(s0 + sg * s), l = Math.hypot(p.dx, p.dz), ux = sg * p.dx / l, uz = sg * p.dz / l, off = c.lane > 0 ? LANES[1] : LANES[0], x = p.x - uz * off, z = p.z + ux * off;
    const y = groundHeight(x, z), e = 1.6, dy = groundHeight(x + ux * e, z + uz * e) - groundHeight(x - ux * e, z - uz * e);
    c.obj.position.set(x, y + 0.03, z); c.obj.rotation.set(-Math.atan2(dy, 2 * e) * c.lane, Math.atan2(ux * c.lane, uz * c.lane), 0, 'YXZ');
  }
}
const LANES = [6.2, 11.9];                  // metres seaward of the rail: eastbound, westbound

// ---------------------------------------------------------------- sea
let waterMat, sky;
function buildSea() {
  const rings = 110, segs = 120, pos = [], idx = [];          // radial grid: needs vertices far out for the curvature drop
  for (let r = 0; r <= rings; r++) { const rr = 300000 * Math.pow(r / rings, 3.0); for (let s = 0; s < segs; s++) { const a = s / segs * Math.PI * 2; pos.push(Math.cos(a) * rr, 0, Math.sin(a) * rr); } }
  for (let r = 0; r < rings; r++) for (let s = 0; s < segs; s++) { const a = r * segs + s, b = r * segs + (s + 1) % segs, c = a + segs, d = b + segs; idx.push(a, b, c, b, d, c); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
  waterMat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: true, side: THREE.DoubleSide,
    uniforms: { uTime: { value: 0 }, uCurv: { value: CURV }, uCam: { value: new THREE.Vector3() }, uShore: { value: null }, uShoreRect: { value: new THREE.Vector4(0, 0, 1, 1) }, uShoreMax: { value: 400 }, uPix: { value: 0.0005 }, uSunC: { value: new THREE.Vector3(SUN_COLOR.r, SUN_COLOR.g, SUN_COLOR.b).multiplyScalar(SUN_POWER) } },
    vertexShader: 'uniform float uCurv; varying vec3 vWp; void main(){ vec4 wp = modelMatrix * vec4(position, 1.0); vWp = wp.xyz; wp.y -= dot(wp.xz, wp.xz) * uCurv; gl_Position = projectionMatrix * viewMatrix * wp; }',
    fragmentShader: `uniform float uTime, uShoreMax, uPix; uniform vec3 uCam, uSunC; varying vec3 vWp; uniform sampler2D uShore; uniform vec4 uShoreRect; ${SKY_GLSL}
      float hash(vec2 p){ vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
      vec3 noised(vec2 x){ vec2 i = floor(x), f = fract(x), u = f*f*f*(f*(f*6.0-15.0)+10.0), du = 30.0*f*f*(f*(f-2.0)+1.0);
        float a = hash(i), b = hash(i + vec2(1,0)), c = hash(i + vec2(0,1)), d = hash(i + vec2(1,1));
        return vec3(a + (b-a)*u.x + (c-a)*u.y + (a-b-c+d)*u.x*u.y, du * (vec2(b-a, c-a) + (a-b-c+d)*u.yx)); }
      void main(){
        vec3 toCam = uCam - vWp; float dist = length(toCam); vec3 V = toCam / dist; vec2 p = vWp.xz, g = vec2(0.0);
        // wave slopes down to the pixel footprint; what is too small to resolve becomes roughness (keeps the sun glitter right at any distance)
        float across = dist * uPix, along = across / max(V.y, 0.02), foot = sqrt(across * min(along, across * 12.0)), rough = 0.0;
        float len = 46.0, slope = 0.050; mat2 rot = mat2(0.86, -0.51, 0.51, 0.86); vec2 q = p, wind = normalize(vec2(0.45, -1.0));
        for (int i = 0; i < 9; i++) {
          float vis = clamp(len / (foot * 3.0) - 0.35, 0.0, 1.0), sp = 1.25 * sqrt(len); vec2 k = vec2(1.0, 2.0);
          vec3 n = noised((q + wind * uTime * sp * (i % 2 == 0 ? 1.0 : 0.7)) / len * k);
          g += n.yz * k * slope * 0.55 * vis; rough += slope * slope * (1.0 - vis * vis) * 1.6; q = rot * q; wind = rot * wind; len *= 0.56; slope *= 1.03;
        }
        float gust = noised(p / 420.0 + uTime * 0.01).x * 0.6 + noised(p / 130.0).x * 0.4; g *= 0.65 + 0.7 * gust; rough = rough * (0.6 + 0.8 * gust) + 0.0009;
        vec3 N = normalize(vec3(-g.x, 1.0, -g.y)); float nv = max(dot(N, V), 0.03), fres = 0.02 + 0.98 * pow(1.0 - nv, 5.0) / (1.0 + 14.0 * rough);
        vec3 R = reflect(-V, N); R.y = abs(R.y) + sqrt(rough) * 0.55; vec3 skyc = skyBase(normalize(R)) * 0.88;
        vec3 Hh = normalize(V + SUN); float nh = max(dot(N, Hh), 0.0), nh2 = nh * nh, m2 = rough * 2.0, D = exp((nh2 - 1.0) / (m2 * nh2)) / (3.14159 * m2 * nh2 * nh2);
        float F = 0.02 + 0.98 * pow(1.0 - max(dot(Hh, V), 0.0), 5.0); vec3 spec = uSunC * min(D * F / (4.0 * max(nv, 0.12)), 14.0); spec = spec / (1.0 + 0.22 * dot(spec, vec3(0.333)));
        vec2 suv = (p - uShoreRect.xy) / (uShoreRect.zw - uShoreRect.xy); float sd = uShoreMax;
        if (suv.x > 0.0 && suv.x < 1.0 && suv.y > 0.0 && suv.y < 1.0) sd = texture2D(uShore, vec2(suv.x, 1.0 - suv.y)).r * uShoreMax;
        vec3 deep = vec3(0.006, 0.040, 0.066), shal = vec3(0.030, 0.150, 0.150); vec3 body = mix(shal, deep, smoothstep(20.0, 330.0, sd)) * (1.0 + 1.6 * max(g.y, 0.0));
        vec3 col = mix(body * 1.5, skyc, fres) + spec;
        // over the photographed surf keep the photo and add only the reflections
        float a = smoothstep(70.0, 235.0, sd); col = mix(skyc * fres + spec * 0.35, col, a); float alpha = mix(clamp(fres * 0.9, 0.0, 1.0), 1.0, a);
        gl_FragColor = vec4(mix(col / max(alpha, 0.05), col, a), alpha);
      }` });
  const sea = new THREE.Mesh(g, waterMat); sea.frustumCulled = false; sea.renderOrder = 5; scene.add(sea);
  sky = makeSky(); scene.add(sky);
}

// ---------------------------------------------------------------- rail line + train
let railMat, railOutline, enoden = null;
function polyline(pts) {
  const cum = [0];
  for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][2] - pts[i - 1][2]));
  return {
    pts, cum, length: cum[cum.length - 1],
    at(s) {
      s = Math.min(Math.max(s, 0), this.length - 0.01);
      let lo = 0, hi = cum.length - 1;
      while (hi - lo > 1) { const m = (lo + hi) >> 1; if (cum[m] <= s) lo = m; else hi = m; }
      const a = pts[lo], b = pts[hi], f = (s - cum[lo]) / Math.max(1e-6, cum[hi] - cum[lo]);
      return { x: a[0] + (b[0] - a[0]) * f, y: a[1] + (b[1] - a[1]) * f, z: a[2] + (b[2] - a[2]) * f, dx: b[0] - a[0], dz: b[2] - a[2] };
    },
    nearest(x, z) {
      let best = 1e18, bs = 0;
      for (let i = 0; i < pts.length; i++) { const d = (pts[i][0] - x) ** 2 + (pts[i][2] - z) ** 2; if (d < best) { best = d; bs = cum[i]; } }
      return bs;
    },
    project(x, z) {                    // exact foot of the perpendicular (arc length)
      let best = 1e18, bs = 0;
      for (let i = 1; i < pts.length; i++) {
        const a = pts[i - 1], b = pts[i], dx = b[0] - a[0], dz = b[2] - a[2], L2 = dx * dx + dz * dz || 1;
        const f = Math.min(Math.max(((x - a[0]) * dx + (z - a[2]) * dz) / L2, 0), 1);
        const d = (a[0] + dx * f - x) ** 2 + (a[2] + dz * f - z) ** 2;
        if (d < best) { best = d; bs = cum[i - 1] + Math.sqrt(L2) * f; }
      }
      return bs;
    } };
}
function buildRail(pieces) {
  const pts = enoden.pts, n = pts.length;
  const pos = new Float32Array(n * 2 * 3), dir = new Float32Array(n * 2 * 2), side = new Float32Array(n * 2), along = new Float32Array(n * 2);
  for (let i = 0; i < n; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)];
    const L = Math.hypot(b[0] - a[0], b[2] - a[2]) || 1, dx = (b[0] - a[0]) / L, dz = (b[2] - a[2]) / L;
    for (let s = 0; s < 2; s++) {
      const k = i * 2 + s;
      pos.set(pts[i], k * 3); dir[k * 2] = dx; dir[k * 2 + 1] = dz; side[k] = s ? 1 : -1; along[k] = enoden.cum[i];
    }
  }
  const idx = [];
  for (let i = 0; i < n - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('aDir', new THREE.BufferAttribute(dir, 2));
  g.setAttribute('aSide', new THREE.BufferAttribute(side, 1));
  g.setAttribute('aAlong', new THREE.BufferAttribute(along, 1));
  g.setIndex(idx);
  const mk = (color, wMul, lift, order) => {
    const m = new THREE.ShaderMaterial({
      side: THREE.DoubleSide, transparent: true, depthWrite: false,
      uniforms: { uCurv: { value: CURV }, uWidth: { value: 6 }, uMul: { value: wMul }, uLift: { value: lift }, uTime: { value: 0 }, uColor: { value: new THREE.Color(color) }, uDash: { value: order > 10 ? 1 : 0 }, uOpacity: { value: 1 } },
      vertexShader: `attribute vec2 aDir; attribute float aSide; attribute float aAlong; uniform float uCurv, uWidth, uMul, uLift; varying float vAlong; varying float vSide;
        void main(){ vec3 p = position; p.xz += vec2(-aDir.y, aDir.x) * aSide * uWidth * uMul * 0.5; p.y += uLift + uWidth * 0.12;
          vAlong = aAlong; vSide = aSide; p.y -= dot(p.xz, p.xz) * uCurv; gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0); }`,
      fragmentShader: `uniform vec3 uColor; uniform float uTime, uWidth, uDash, uOpacity; varying float vAlong; varying float vSide;
        void main(){ vec3 c = uColor; float a = uOpacity;
          if (uDash > 0.5) { float f = fract((vAlong - uTime * uWidth * 2.2) / (uWidth * 7.0)); c = mix(c, vec3(1.0), smoothstep(0.0, 0.08, f) * (1.0 - smoothstep(0.42, 0.5, f)) * 0.85); }
          gl_FragColor = vec4(c * 2.6, a);
        }` });
    const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = order; scene.add(mesh); return m;
  };
  railOutline = mk(0x111111, 1.55, 1.2, 10);
  railMat = mk(0xffc400, 1.0, 1.4, 11);
}

let train, gates = [];                  // gates: the crossing with its booms up, and with its booms down
// adopt a hand-made model: shared curvature/shader patch + shadows
function adopt(obj) {
  const seen = new Set();
  obj.traverse(m => {
    if (!m.isMesh) return;
    m.castShadow = m.receiveShadow = true;
    for (const mat of Array.isArray(m.material) ? m.material : [m.material]) if (!seen.has(mat)) { seen.add(mat); patch(mat); }
  });
  return obj;
}
const RAIL_TOP = 0.363;                // rail head above the track-bed height used by the crossing model
function buildTrain() {
  train = new THREE.Group();
  train.cars = ['rear', 'none', 'none', 'front'].map(cab => { const c = adopt(buildCar({ cab })); train.add(c); return c; });
  scene.add(train);
}
function placeTrain(sCenter) {
  const gap = 12.8, half = 4.2;        // sit each car on its two bogies
  train.cars.forEach((car, i) => {
    const s = sCenter + (i - 1.5) * gap, a = enoden.at(s - half), b = enoden.at(s + half);
    car.position.set((a.x + b.x) / 2, (a.y + b.y) / 2 + RAIL_TOP, (a.z + b.z) / 2);
    car.rotation.set(-Math.atan2(b.y - a.y, 2 * half), Math.atan2(b.x - a.x, b.z - a.z), 0, 'YXZ');
  });
}

// Plain track continuing the crossing model (which covers +-50 m) to +-400 m, same gauge and rail height
function buildTrack() {
  const s0 = enoden.nearest(CROSSING.x, CROSSING.z), g = new THREE.Group();
  const lam = c => std({ color: c });
  const ribbon = (sa, sb, off, w, y, mat) => {
    const pos = [], idx = [], n = Math.ceil((sb - sa) / 4);
    for (let i = 0; i <= n; i++) {
      const p = enoden.at(sa + (sb - sa) * i / n), L = Math.hypot(p.dx, p.dz), nx = -p.dz / L, nz = p.dx / L;
      for (const e of [-1, 1]) pos.push(p.x + nx * (off + e * w / 2), p.y + y, p.z + nz * (off + e * w / 2));
      if (i < n) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('normal', new THREE.Float32BufferAttribute(pos.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); geo.setIndex(idx);
    g.add(new THREE.Mesh(geo, mat));
  };
  const bed = lam(0x7a6a5e), rail = std({ color: 0x9a918a, roughness: 0.4, metalness: 0.6 }), wood = lam(0x5a4c42), M = new THREE.Matrix4(), q = [];
  for (const [a, b] of [[s0 - 400, s0 - 49.5], [s0 + 49.5, s0 + 400]]) {
    ribbon(a, b, 0, 3.2, 0.10, bed);
    for (const o of [-0.567, 0.567]) ribbon(a, b, o, 0.09, RAIL_TOP, rail);
    for (let s = a; s < b; s += 0.62) { const p = enoden.at(s); q.push([p.x, p.y + 0.16, p.z, Math.atan2(p.dx, p.dz)]); }
  }
  const sl = new THREE.InstancedMesh(new THREE.BoxGeometry(2.1, 0.14, 0.22), wood, q.length);
  q.forEach((v, i) => sl.setMatrixAt(i, M.makeRotationY(v[3]).setPosition(v[0], v[1], v[2]))); sl.frustumCulled = false; g.add(sl);
  scene.add(adopt(g)); detail.push(g);
}

// ---------------------------------------------------------------- hand-made models placed on the map
const detail = [];                     // small objects: only drawn when the camera is close
function buildModels(sites) {
  const g = sites.find(s => s.key === 'gym');
  const base = 34.35;                  // metres above sea level of the gym model's y = 0: the datum its measured roof heights were fitted to
  const gym = buildGym(); adopt(gym);
  const GYM = { roof: { roughness: 0.38, metalness: 0.35 }, glass: slots.glass, wall: { roughness: 0.85 }, frame: slots.frame };
  gym.traverse(m => { if (m.isMesh) m.material = patch(std({ vertexColors: true, ...(GYM[m.userData.slot] || GYM.roof) }), { vary: m.userData.slot === 'roof' }); }); gym.position.set(g.x, base, g.z); scene.add(gym);
  const y0 = enoden.at(enoden.nearest(CROSSING.x, CROSSING.z)).y, groundAt = (x, z) => groundHeight(CROSSING.x + x, CROSSING.z + z) - y0;
  const c = new THREE.Group(); gates = [false, true].map(closed => { const k = adopt(buildCrossing(groundAt, closed)); c.add(k); return k; }); c.position.set(CROSSING.x, y0 + 0.05, CROSSING.z); scene.add(c); detail.push(c);
  const st = street; st.traverse(m => { if (m.isMesh && slots[m.userData.slot]) { m.material = material(m.userData.slot); m.castShadow = m.receiveShadow = true; } }); st.position.copy(c.position); scene.add(st); detail.push(st);
}

// ---------------------------------------------------------------- highlight ring (photo area etc.)
let ring;
function buildRing() {
  const g = new THREE.RingGeometry(0.78, 1.0, 64); g.rotateX(-Math.PI / 2);
  ring = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffd400).multiplyScalar(2.6), transparent: true, depthTest: false, side: THREE.DoubleSide }));
  ring.renderOrder = 20; ring.visible = false; scene.add(ring);
}

// ---------------------------------------------------------------- UI
const $ = id => document.getElementById(id);
const pinEls = {};
function setPins(pins, cam) {
  const used = new Set();
  const v = new THREE.Vector3();
  for (const p of pins) {
    used.add(p.id);
    let el = pinEls[p.id];
    if (!el) {
      el = pinEls[p.id] = document.createElement('div'); el.className = 'pin' + (p.small ? ' small' : '') + (p.down ? ' down' : '');
      el.innerHTML = `<div class="lab">${p.html}</div><div class="stem"></div><div class="dot"></div>`;
      if (p.shift) el.querySelector('.lab').style.transform = `translateX(${p.shift}px)`;
      $('pins').appendChild(el);
    }
    v.set(p.x, p.y - (p.x * p.x + p.z * p.z) * CURV, p.z).project(cam);
    const sx = (v.x * 0.5 + 0.5) * W, sy = (-v.y * 0.5 + 0.5) * H;
    const show = v.z < 1 && p.alpha > 0.01;
    el.style.display = show ? 'flex' : 'none';
    el.style.left = sx + 'px'; el.style.top = (sy + (p.down ? -13 : 13)) + 'px';
    el.style.opacity = p.alpha;
    el.querySelector('.stem').style.height = Math.round((p.stem || 120) * Math.min(1, p.alpha * 1.4)) + 'px';
  }
  for (const id in pinEls) if (!used.has(id)) pinEls[id].style.display = 'none';
}

// ---------------------------------------------------------------- opening inset and picture cards
const vecLerp = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
function setWipe(w) {
  const el = $('wipe'), wl = $('wl'), on = !!w && w.r > 12; el.style.display = wl.style.display = on ? 'block' : 'none'; if (!on) return;
  if (!el.firstChild) el.innerHTML = `<svg><path id="wL" d="${JAPAN.land}" fill="#f4efe2" stroke="#111" stroke-width="1.6"/><path id="wD" d="${JAPAN.detail}" fill="#f4efe2" stroke="#8d8a80" stroke-width="2"/><path id="wK" d="${JAPAN.kanagawa}" fill="#ff3b30" stroke="#111" stroke-width="3"/><circle id="wR" fill="none" stroke="#ff3b30"/><circle id="wP" fill="#ffd400" stroke="#111"/></svg>`;
  Object.assign(el.style, { left: w.x - w.r + 'px', top: w.y - w.r + 'px', width: 2 * w.r + 'px', height: 2 * w.r + 'px' });
  const [a, b, c, d] = JAPAN.kbounds, kx = (a + c) / 2, ky = (b + d) / 2, A = [470, 285, Math.log(690)], B = [kx, ky + 1.2, Math.log(36)], k = w.zoom, sz = Math.exp(A[2] + (B[2] - A[2]) * k);
  const m = k <= 0 ? 0 : (1 - sz / 690) / (1 - 36 / 690), cx = A[0] + (B[0] - A[0]) * m, cy = A[1] + (B[1] - A[1]) * m;     // keeps the zoom aimed at Kanagawa
  el.firstChild.setAttribute('viewBox', `${cx - sz / 2} ${cy - sz / 2} ${sz} ${sz}`);
  const u = sz / (2 * w.r), set = (id, o) => { for (const n in o) $(id).setAttribute(n, o[n]); }, beat = (w.t * 1.25) % 1;   // u: map units per screen pixel
  set('wD', { opacity: Math.max(0, Math.min(1, (k - .45) * 3)) }); set('wK', { 'stroke-width': 1.5 + 2.5 * k });
  set('wR', k < .5 ? { cx: kx, cy: ky, r: (16 + 60 * beat) * u, 'stroke-width': 7 * u, opacity: (1 - beat) * (1 - 2 * k) } : { cx: JAPAN.shonan[0], cy: JAPAN.shonan[1], r: (18 + 60 * beat) * u, 'stroke-width': 8 * u, opacity: (1 - beat) * (2 * k - 1) });
  set('wP', { cx: JAPAN.shonan[0], cy: JAPAN.shonan[1], r: 17 * u, 'stroke-width': 6 * u, opacity: Math.max(0, 2 * k - 1) });
  const html = k < .45 ? 'JAPAN<span class="ja">日本</span>' : 'KANAGAWA<span class="ja">神奈川県</span>'; if (wl.dataset.h !== html) { wl.dataset.h = html; wl.innerHTML = html; }
  const full = 275 + 120 * Math.min(1, Math.max(0, (w.x - 765) / -225)), op = Math.min(1, w.r / full) ** 3; Object.assign(wl.style, { left: w.x + 'px', top: w.y + w.r - 34 + 'px', opacity: op });
}
const cardEls = {};
function setCards(cards) {
  for (const id in cardEls) cardEls[id].style.display = 'none';
  for (const c of cards) {
    const el = cardEls[c.id]; if (!el || el.dataset.bad) continue;
    const e = c.id === 'cover' ? 1 : c.in; el.style.display = 'block'; el.style.opacity = Math.min(e, c.id === 'cover' ? 1 : c.out);
    el.style.transform = c.id === 'cover' ? `translateX(${-560 * (1 - c.out)}px) rotate(${c.tilt}deg)` : `translateY(${(1 - e) * 40}px) scale(${0.94 + 0.06 * e})`;
    el.firstChild.style.transform = `scale(${1.0 + 0.05 * c.k})`;
  }
}
async function loadCards(list) {                    // the pictures live in 3d/private and are simply left out when they are missing
  for (const c of list) {
    const el = cardEls[c.id] = document.createElement('div'); el.className = 'card'; el.innerHTML = `<img src="/private/${c.id}.jpg">${c.label ? `<div class="lb">${c.label}</div>` : ''}${c.credit ? `<div class="cr">${c.credit}</div>` : ''}`;
    Object.assign(el.style, { left: c.x + 'px', top: c.y + 'px', width: c.w + 'px', height: c.h + 'px', display: 'none' }); $('cards').appendChild(el);
    await el.firstChild.decode().catch(() => { el.dataset.bad = 1; });
  }
}

const fitCache = {};
function setTitle(html, hasNum) {
  const el = $('title');
  if (el.dataset.html !== html) {
    el.dataset.html = html; el.innerHTML = html;
    if (!(html in fitCache)) {
      let size = 118; const maxW = hasNum ? 800 : 930;
      el.style.fontSize = size + 'px';
      while (el.scrollWidth > maxW && size > 60) { size -= 2; el.style.fontSize = size + 'px'; }
      fitCache[html] = size;
    }
    el.style.fontSize = fitCache[html] + 'px';
  }
}

// ---------------------------------------------------------------- camera + frame
let TL;
const tmpT = new THREE.Vector3();
function applyCamera(c) {
  const h = rad(c.heading), p = rad(c.pitch);
  const dir = new THREE.Vector3(Math.sin(h) * Math.cos(p), -Math.sin(p), -Math.cos(h) * Math.cos(p));
  tmpT.set(c.x, c.y, c.z);
  camera.position.copy(tmpT).addScaledVector(dir, -c.dist);
  const gh = groundHeight(camera.position.x, camera.position.z);
  const clear = c.clear ?? (c.dist < 200 ? 5 : 12);
  if (camera.position.y < gh + clear) camera.position.y = gh + clear;
  camera.fov = c.fov; camera.near = Math.min(Math.max(c.dist * 0.02, 1.5), 300); camera.far = 420000;
  // curvature: the world sinks away from the origin, so sink the camera + target the same way
  const drop = (c.x * c.x + c.z * c.z) * CURV;
  camera.position.y -= drop;
  camera.up.set(0, 1, 0);
  camera.lookAt(c.x, c.y - drop, c.z);
  if (c.shiftY) camera.setViewOffset(W, H, 0, c.shiftY * H, W, H); else camera.clearViewOffset();
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
  return drop;
}

// Shadow maps are drawn once per frame, before the sub-frames, with trees one detail level coarser. Outer maps only when their box moved.
const tiny = new THREE.WebGLRenderTarget(1, 1), blind = new THREE.PerspectiveCamera(1, 1, 0.1, 0.2); blind.position.set(0, 90000, 0); blind.lookAt(0, 1e6, 1); blind.updateMatrixWorld();
function drawShadows(focus, dist, cp) {
  const dirty = fitSun(suns, focus, dist); suns[0].shadow.needsUpdate = true; suns[1].shadow.needsUpdate = dirty[1]; suns[2].shadow.needsUpdate = dirty[2];
  window.groveLod(1); renderer.shadowMap.needsUpdate = true; renderer.setRenderTarget(tiny); renderer.render(scene, blind); renderer.shadowMap.needsUpdate = false; window.groveLod(0);
}
window.renderAt = t => {
  const f0 = TL.frame(t); if (window.CAM) { Object.assign(f0.cam, window.CAM); f0.cam.y = groundHeight(f0.cam.x, f0.cam.z) + (window.CAM.up || 0); }
  applyCamera(f0.cam); renderer.info.reset();
  if (LAYER !== 'ui') draw3D(t, f0);
  if (LAYER !== '3d') drawUI(f0);
  return { tris: renderer.info.render.triangles, calls: renderer.info.render.calls };
};
function draw3D(t, f0) {
  const cp = camera.position, dist = f0.cam.dist, focus = new THREE.Vector3(f0.cam.x, f0.cam.y, f0.cam.z);
  if (dist < 700) focus.addScaledVector(new THREE.Vector3(cp.x, f0.cam.y, cp.z).sub(focus), 0.18);
  for (const m of city) { const d = m.userData.c.distanceTo(cp); m.visible = dist < 9000 && (m.userData.lod === 2 ? !/none/.test(m.userData.slot) : d < 1500 || !/frame|glass|metal$|dark|wood/.test(m.userData.slot)); m.castShadow = d < Math.max(3000, dist * 4) && m.userData.slot !== 'glass'; }
  const groveLod = coarse => { for (const g of groves) { const d = Math.max(g.c.distanceTo(cp) - 40, 0), l = d > Math.max(2600, dist * 1.6) || dist > 5000 ? -1 : d < 75 ? 0 : d < 330 ? 1 : 2; g.lods.forEach((a, i) => a.forEach(m => { m.visible = i === (l < 0 ? l : Math.min(l + coarse, 2)); })); } }; groveLod(0); window.groveLod = groveLod;
  const w = Math.min(Math.max(dist * 0.0075, 2.6), 150);
  for (const m of [railMat, railOutline]) { m.uniforms.uWidth.value = w; m.uniforms.uTime.value = t; m.uniforms.uOpacity.value = f0.rail; }
  railMat.visible = railOutline.visible = f0.rail > 0.01;
  for (const o of detail) o.visible = dist < 2500; if (cars) cars.group.visible = dist < 2500;
  gates.forEach((g, i) => { g.visible = i === (f0.train != null ? 1 : 0); });
  train.visible = f0.train != null && dist < 4000; if (f0.train != null) placeTrain(f0.train); placeCars(t);
  ring.visible = !!f0.ring; if (f0.ring) { ring.position.set(f0.ring.x, f0.ring.y + 1.5, f0.ring.z); ring.scale.setScalar(f0.ring.r); ring.material.opacity = f0.ring.alpha; }
  drawShadows(focus, dist, cp);
  waterMat.uniforms.uPix.value = 2 * Math.tan(rad(f0.cam.fov / 2)) / (H * SCALE);
  film.begin();
  const HALT = [[.5, .333], [.25, .667], [.75, .111], [.125, .444], [.625, .778], [.375, .222], [.875, .556], [.0625, .889]], still = window.CAM || !(SHUTTER > 0);
  for (let i = 0; i < SUB; i++) {
    const tt = still ? t : t + ((i + .5) / SUB - .5) * SHUTTER;
    if (!still) { const f = TL.frame(tt); applyCamera(f.cam); if (f.train != null) placeTrain(f.train); placeCars(tt); }
    const j = HALT[i % 8]; camera.setViewOffset(W * SCALE, H * SCALE, j[0] - .5, j[1] - .5, W * SCALE, H * SCALE); camera.updateProjectionMatrix();
    jitter.value = i; waterMat.uniforms.uTime.value = sky.material.uniforms.uTime.value = tt; waterMat.uniforms.uCam.value.copy(camera.position);
    film.add(scene, camera, 1 / SUB, i, dist > 5000 ? 0.45 : 1);
  }
  film.end(EXPOSURE);
  camera.clearViewOffset(); applyCamera(f0.cam);
}
function drawUI(f) {
  setWipe(f.wipe); setCards(f.cards || []);
  $('num').style.display = f.ui.num ? 'flex' : 'none'; $('num').textContent = f.ui.num || '';
  setTitle(f.ui.title || '', !!f.ui.num);
  $('place').innerHTML = f.ui.place || ''; $('place').style.opacity = f.ui.late ?? 1;
  $('tag').style.display = f.ui.tag ? 'inline-block' : 'none'; $('tag').textContent = f.ui.tag || '';
  $('top').style.opacity = f.ui.alpha ?? 1;
  $('sub').innerHTML = f.sub || '';
  $('credit').textContent = f.credit || '';
  setPins(f.pins, camera);
}

Object.assign(window, { DBG: { THREE, renderer, scene, camera, film, suns, city, groves, detail } });
window.projectPoint = (x, z, up = 0) => {
  const v = new THREE.Vector3(x, groundHeight(x, z) + up - (x * x + z * z) * CURV, z).project(camera);
  return [Math.round((v.x * 0.5 + 0.5) * W), Math.round((-v.y * 0.5 + 0.5) * H), +v.z.toFixed(4)];
};
// Near-miss check: closest building/terrain hit along a few view rays, for every sampled time (metres)
window.clearance = (t0, t1, dt) => {
  const rc = new THREE.Raycaster(), out = [], d = new THREE.Vector3();
  const near = city.filter(m => { m.geometry.boundingSphere || m.geometry.computeBoundingSphere(); return true; });
  for (let t = t0; t < t1; t += dt) {
    const c = TL.frame(t).cam; if (c.dist > 900) continue;
    applyCamera(c); for (const m of near) m.material.side = THREE.DoubleSide; let best = 1e9;
    for (const [x, y] of [[0, 0], [-.8, 0], [.8, 0], [0, -.5], [-.8, -.8], [.8, -.8]]) {
      rc.setFromCamera(new THREE.Vector2(x, y), camera); rc.far = 40; rc.near = 0;
      const h = rc.intersectObjects(near, false)[0]; if (h) best = Math.min(best, h.distance);
    }
    let tree = 1e9; for (const [x, y, z, h, w] of TREES) { const q = camera.position, r = h * w * 0.5; if (Math.abs(q.x - x) < 25 && Math.abs(q.z - z) < 25) tree = Math.min(tree, Math.hypot(Math.max(Math.hypot(q.x - x, q.z - z) - r, 0), Math.max(q.y - y - h, 0))); }
    if (best < 25 || tree < 9) out.push([+t.toFixed(2), `building ${best > 1e8 ? '-' : best.toFixed(1)} / tree ${tree > 1e8 ? '-' : tree.toFixed(1)}`]);
  }
  for (const m of near) m.material.side = THREE.FrontSide;
  return out;
};
window.camTest = c => { applyCamera({ fov: 42, ...c, y: c.y ?? groundHeight(c.x, c.z) }); };

async function init() {
  const j = u => fetch(BUILD + u).then(r => r.json()), [sc, sx, sg, sr] = await Promise.all(['scene.json', 'survey_cross.json', 'survey_gym.json', 'survey_rest.json'].map(j));
  const sv = [sx, sg].map(s => ({ name: 'sv_' + s.area, prio: 5, survey: true, rect: s.rect, gw: s.gw, gh: s.gh, heights: s.heights, chunks: s.chunks }));
  const metas = [...Object.values(sc.patches), ...sv];
  enoden = polyline(sc.rail.enoden[0]); buildMaterials();
  for (const m of metas) await buildPatch(m, metas);
  if (LAYER === '3d') $('ui').style.display = 'none';
  if (LAYER === 'ui') { $('c').style.display = 'none'; document.documentElement.style.background = document.body.style.background = 'transparent'; }
  else {
  await buildCity(); buildSea(); buildRail(sc.rail.enoden); buildTrain(); buildModels(sc.sites); buildTrack(); buildRing();
  buildTrees([{ trees: sx.trees }, { trees: sg.trees }, { trees: sr.trees, est: true }]); if (buildCars) buildTraffic(sc);
  const sh = sc.patches.strip.shore;
  if (sh) {
    const t = await new Promise(r => texLoader.load(BUILD + sh.file, r));
    t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false;
    waterMat.uniforms.uShore.value = t; waterMat.uniforms.uShoreRect.value.set(...sh.rect); waterMat.uniforms.uShoreMax.value = sh.max;
  }
  }
  TL = buildTimeline(sc, { groundHeight, enoden });
  window.DURATION = TL.duration; window.STILLS = TL.stills; await loadCards(TL.cards);
  await document.fonts.ready;
  for (const f of ['400 60px Anton', '900 40px Inter', '800 24px Inter', '900 30px "Noto Sans JP"']) await document.fonts.load(f, 'Aあ鎌倉高校前駅江の島秋葉台文化体育館鵠沼海岸県立踏切日本神奈川県湘南富士山腰越ラッコ公園撮影コーナー号の・');
  window.renderAt(0);
  window.ready = true;
}
init().catch(e => { window.initError = String(e && e.stack || e); console.error(e); });
