// 3D maps of three regions (Shonan, Hiroshima, Noshiro) for "The Real Map of Slam Dunk", 16:9.
// Each region has its own local metres and its own group; only the region the camera is in is drawn. Shared code: ../../3d/web.
import * as THREE from 'three';
import { JAPAN } from './japan.js';
import { buildTimeline } from './timeline.js';
import { buildTreeKit } from './models/vegetation.js';
import { buildSurfaces, buildDetail } from './models/surfaces.js';
import { CURV, curvC, SKY_GLSL, SUN_POWER, SUN_COLOR, makeSky, makeSun, fitSun, patch, jitter, detailTex, Film } from './look.js';
import { PLACES, buildRoute } from './places.js';

const W = 1920, H = 1080, Q = new URLSearchParams(location.search), ALL = ['shonan', 'hiroshima', 'noshiro'];
const REGIONS = Q.get('only') ? Q.get('only').split(',') : ALL;          // only=noshiro: load just the regions a chapter needs
const SCALE = Number(Q.get('scale') || 1), SUB = Number(Q.get('sub') || 4), SHUTTER = Number(Q.get('shutter') || 0), LAYER = Q.get('layer') || '', EXPOSURE = Number(Q.get('exp') || 1.5);

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(Math.round(W * SCALE), Math.round(H * SCALE), false);
canvas.style.width = W + 'px'; canvas.style.height = H + 'px';
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.BasicShadowMap; renderer.shadowMap.autoUpdate = false;
renderer.info.autoReset = false;
const film = new Film(renderer, canvas.width, canvas.height);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, W / H, 5, 400000);
const rad = d => d * Math.PI / 180;
const suns = makeSun(SCALE < 0.75 ? 2048 : 4096); for (const l of suns) scene.add(l, l.target);
const std = o => new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0, ...o });
{ const s = new THREE.Scene(); s.add(makeSky({ clouds: true, ground: true, sat: /dusk|dawn/.test(globalThis.FILM_LOOK) ? 0.22 : 0.45 })); const g = new THREE.PMREMGenerator(renderer);
  scene.environment = g.fromScene(s, 0, 1, 1000).texture; scene.environmentIntensity = 1.05; }

// trees shrink away between 1250 and 1500 m, where the photo of the forest takes over
const treeHook = { key: 'tree', uniforms: {}, vert: '', move: `
#ifdef USE_INSTANCING
  { vec3 o = (modelMatrix * vec4(instanceMatrix[3].xyz, 1.0)).xyz; wpC.xyz = mix(o, wpC.xyz, 1.0 - smoothstep(1250.0, 1500.0, distance(cameraPosition, o))); }
#endif
` };
// ---------------------------------------------------------------- regions
const R = {}; let A = null;                 // A: the region that is being built or drawn
function setRegion(n) { if (A && A === R[n]) return; A = R[n]; for (const k in R) R[k].group.visible = R[k] === A; for (const l of suns) l.userData.key = null; }
// ---------------------------------------------------------------- terrain
function sampleGrid(p, x, z) {
  const m = p.meta, [x0, z0, x1, z1] = m.rect;
  let fx = (x - x0) / (x1 - x0) * (m.gw - 1), fz = (z - z0) / (z1 - z0) * (m.gh - 1);
  fx = Math.min(Math.max(fx, 0), m.gw - 1.001); fz = Math.min(Math.max(fz, 0), m.gh - 1.001);
  const ix = Math.floor(fx), iz = Math.floor(fz), ax = fx - ix, az = fz - iz, h = p.heights, w = m.gw;
  return h[iz * w + ix] * (1 - ax) * (1 - az) + h[iz * w + ix + 1] * ax * (1 - az) + h[(iz + 1) * w + ix] * (1 - ax) * az + h[(iz + 1) * w + ix + 1] * ax * az;
}
function groundHeight(x, z) {
  for (const p of A.stack) { const r = p.meta.rect; if (x >= r[0] && x <= r[2] && z >= r[1] && z <= r[3]) return sampleGrid(p, x, z); }
  return 0;
}

const texLoader = new THREE.TextureLoader();
function loadTex(url) {
  return new Promise((res, rej) => texLoader.load(url, t => {
    t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 2; t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; res(t);
  }, undefined, rej));
}

async function buildPatch(meta, all) {
  const heights = new Float32Array(await (await fetch(A.build + meta.heights)).arrayBuffer()), p = A.patches[meta.name] = { meta, heights }; A.stack = Object.values(A.patches).sort((a, b) => b.meta.prio - a.meta.prio); PLACES[A.name].carve?.(meta, heights, { sc: A.sc, polyline, groundHeight });
  if (LAYER === 'ui') return;
  const step0 = (meta.rect[2] - meta.rect[0]) / (meta.gw - 1);
  const rects = all.filter(o => o.prio > meta.prio && o.rect[0] < meta.rect[2] && o.rect[2] > meta.rect[0] && o.rect[1] < meta.rect[3] && o.rect[3] > meta.rect[1]).map(o => {
    const ins = o.survey ? 0.5 : step0 * 2.5; return new THREE.Vector4(o.rect[0] + ins, o.rect[1] + ins, o.rect[2] - ins, o.rect[3] - ins); });
  const cells = [], S = meta.prio >= 5 ? 125 : meta.prio >= 2 ? 620 : 4000;
  for (const ch of meta.chunks) { const [a, b, c, d] = ch.rect, n = Math.max(1, Math.round((c - a) / S)), m = Math.max(1, Math.round((d - b) / S));
    for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) cells.push({ ch, rect: [a + (c - a) * i / n, b + (d - b) * j / m, a + (c - a) * (i + 1) / n, b + (d - b) * (j + 1) / m] }); }
  for (const { ch, rect } of cells) {
    const [x0, z0, x1, z1] = rect, [u0, v0, u1, v1] = ch.rect, step = step0 * (meta.prio >= 5 && !PLACES[A.name].fine?.((x0 + x1) / 2, (z0 + z1) / 2) ? 2 : 1), sink = PLACES[A.name].sink?.(meta);
    const nx = Math.max(1, Math.round((x1 - x0) / step)), nz = Math.max(1, Math.round((z1 - z0) / step));
    const pos = new Float32Array((nx + 1) * (nz + 1) * 3), uv = new Float32Array((nx + 1) * (nz + 1) * 2), nor = new Float32Array((nx + 1) * (nz + 1) * 3); let k = 0, u = 0, w = 0; const e = step;
    for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) {
      const x = x0 + (x1 - x0) * i / nx, z = z0 + (z1 - z0) * j / nz, y = sampleGrid(p, x, z);
      pos[k++] = x; pos[k++] = y - (sink ? sink(x, z) : 0); pos[k++] = z; uv[u++] = (x - u0) / (u1 - u0); uv[u++] = 1 - (z - v0) / (v1 - v0);
      const a = sampleGrid(p, x - e, z) - sampleGrid(p, x + e, z), c = sampleGrid(p, x, z - e) - sampleGrid(p, x, z + e), l = Math.hypot(a, 2 * e, c); nor[w++] = a / l; nor[w++] = 2 * e / l; nor[w++] = c / l;
    }
    const idx = new Uint32Array(nx * nz * 6); let q = 0;
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i, b = a + 1, c = a + nx + 1, d = c + 1; idx[q++] = a; idx[q++] = c; idx[q++] = b; idx[q++] = b; idx[q++] = c; idx[q++] = d; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeBoundingSphere();
    ch.mat ??= (async () => patch(std({ map: await loadTex(A.build + ch.tex), envMapIntensity: 0.9, }), { rects, sea: meta.prio <= 1, grade: GRADE[A.name + '_' + meta.name] || GRADE[meta.name] || (meta.survey ? GRADE.sv : GRADE[A.name]), detail: meta.prio >= 3 }))();
    const mesh = new THREE.Mesh(g, await ch.mat); mesh.receiveShadow = true; mesh.castShadow = meta.prio >= 1; mesh.userData.prio = meta.prio; A.group.add(mesh);
  }
}
// photo -> albedo: contrast and colour matched by eye between the sources
const GRADE = { far: { sat: 0.72, con: 0.92, gain: 1.45 }, sv: { sat: 1.42, con: 1.38, gain: 0.62 }, shonan: { sat: 1.12, con: 1.05, gain: 1.0 }, shonan_mid: { sat: 1.38, con: 1.12, gain: 1.16 }, shonan_midh: { sat: 1.38, con: 1.12, gain: 1.16 }, shonan_far: { sat: 0.46, con: 0.92, gain: 1.42 }, shonan_ring: { sat: 1.38, con: 1.12, gain: 1.16 }, hiroshima: { sat: 1.05, con: 1.08, gain: 1.05 }, noshiro: { sat: 1.15, con: 1.06, gain: 1.0 } };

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
async function buildCity() {
  const [meta, buf] = await Promise.all([fetch(A.build + 'city.json').then(r => r.json()), fetch(A.build + 'city.bin').then(r => r.arrayBuffer())]);
  for (const m of meta) {
    let o = m.off; const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(buf, o, m.nv * 3), 3)); o += m.nv * 12;
    g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(buf, o, m.nv * 2), 2)); o += m.nv * 8;
    g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(buf, o, m.nv * 4), 4, true)); o += m.nv * 4;
    g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(buf, o, m.nv * 4), 4, true)); o += m.nv * 4;
    g.setIndex(new THREE.BufferAttribute(new Uint32Array(buf, o, m.ni), 1)); g.computeBoundingSphere();
    const mesh = new THREE.Mesh(g, material(m.slot, 4)); mesh.castShadow = mesh.receiveShadow = true; mesh.userData = { c: new THREE.Vector3(...m.c), lod: m.lod, slot: m.slot }; A.city.push(mesh); A.group.add(mesh);
  }
}

// ---------------------------------------------------------------- forest: measured crowns, or crowns read from the photo -> instanced trees
const CELLT = 62.5; let kit = null;
// Japanese cedar: a tall narrow cone of drooping sprays
function cedarKit(mat, wood) {
  const mk = (layers, k) => {
    const pos = [], nor = [], uv = [], col = [], idx = [];
    for (let l = 0; l < layers; l++) { const f = l / (layers - 1), y = 0.10 + 0.82 * f, r = 0.17 * Math.pow(1 - f, 0.72) + 0.022, h = 0.80 / layers * 2.0;
      for (let i = 0; i < k; i++) { const a = (i + (l % 2) * .5 + Math.sin(l * 7.3 + i) * .13) / k * 6.2832, c = Math.cos(a), s = Math.sin(a), w = r * 5.4 / k * (0.9 + 0.2 * Math.sin(l * 3.1 + i * 5.7)), rr = r * (0.88 + 0.24 * Math.sin(l * 12.9 + i * 4.1) ** 2), n = pos.length / 3, sh = 0.62 + 0.45 * f;
        for (const [e, t] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { const q = t ? 0.10 * rr : rr, wy = t ? y + h * .72 : y - h * .34; pos.push(c * q - s * e * w * (t ? .55 : 1), wy, s * q + c * e * w * (t ? .55 : 1)); nor.push(c * .8, .6, s * .8); uv.push(e * .5 + .5, t); const v = sh * (t ? .72 : 1.05); col.push(v, v, v); }
        idx.push(n, n + 1, n + 2, n, n + 2, n + 3); } }
    const g = new THREE.BufferGeometry(); for (const [n, a, s] of [['position', pos, 3], ['normal', nor, 3], ['uv', uv, 2], ['color', col, 3]]) g.setAttribute(n, new THREE.Float32BufferAttribute(a, s)); g.setIndex(idx); g.computeBoundingSphere(); return g; };
  return { name: 'cedar', width: 0.36, lods: [[15, 9], [10, 7], [7, 5]].map(([a, b]) => ({ parts: [{ geometry: mk(a, b), material: mat }] })) };
}
function buildTrees(lists) {
  const groves = A.groves, rnd = (x, z, k) => { const v = Math.sin(x * 12.9898 + z * 78.233 + k * 37.719) * 43758.5453; return v - Math.floor(v); };
  if (!kit) { kit = Object.fromEntries(buildTreeKit().species.map(s => [s.name, s])); kit.cedar = cedarKit(kit.pine.lods[0].parts.at(-1).material); }
  for (const s of Object.values(kit)) for (const l of s.lods) for (const p of l.parts) if (!p.material.userData.done) { p.material.userData.done = 1; p.material.envMapIntensity = 0.9; patch(p.material, { leaf: p.material.alphaTest > 0, hook: treeHook }); }
  const cells = new Map(), lin = v => Math.pow(v / 255, 2.2); const TREEPOS = A.treepos = new Map(), no = PLACES[A.name].noTree;
  for (const { trees, est } of lists) for (const [x, z, y, h, r, R, G, B] of trees) { if (no?.(x, z, h)) continue; const pine = PLACES[A.name].pine?.(x, z, h);
    const a = rnd(x, z, 1), warm = R - G, lum = (R + G + B) / 3, patchy = rnd(Math.floor(x / 90), Math.floor(z / 90), 3), dark = lum < 62 && warm < 4 && patchy < .8;
    const sp = pine && a < .4 ? 'pine' : h < 1.9 ? (a < 0.35 ? 'grassTuft' : 'shrub') : h < 3.4 ? 'shrub' : h > 8.5 && dark ? 'cedar' : warm > 9 && h > 3.5 ? (a < .55 ? 'cherry' : 'ginkgo') : a < 0.5 ? 'camphor' : 'chinquapin';
    const key = Math.floor(x / CELLT) + '_' + Math.floor(z / CELLT); let c = cells.get(key); if (!c) cells.set(key, c = { c: new THREE.Vector3((Math.floor(x / CELLT) + .5) * CELLT, y, (Math.floor(z / CELLT) + .5) * CELLT), by: {}, est, near: [] });
    const l = (lin(R) + lin(G) + lin(B)) / 3 + 1e-3, k = Math.min(Math.max(l / 0.085, 0.5), 1.55) * (0.68 + 0.26 * rnd(x, z, 5)), mix = (v, q) => (1 + (v / l - q) * 0.75) * k;
    // autumn: broadleaf crowns take the measured tone, some of them turn
    const turn = est ? rnd(x, z, 8) : 0.5, hot = turn > .86 ? [1.55, .72, .5] : turn > .70 ? [1.35, 1.0, .5] : [1, 1, 1];
    const col = sp === 'cedar' ? [k * .62, k * .80, k * .66] : sp === 'cherry' || sp === 'ginkgo' ? [k * .95, k * .85, k * .8] : [mix(lin(R), .82) * 1.05 * hot[0], mix(lin(G), 1.2) * 0.70 * hot[1], mix(lin(B), .75) * 0.85 * hot[2]].map(v => Math.max(v, .05));
    (c.by[sp] ??= []).push([x, y, z, h, sp === 'cedar' ? Math.min(Math.max(2 * r / (.42 * h), .8), 1.5) : Math.min(Math.max(2 * r / (kit[sp].width * h), 0.7), 1.7), rnd(x, z, 2) * 6.283, col]); c.near.push([x, y, z, h, 2 * r / h]);
  }
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), S = new THREE.Vector3(), K = new THREE.Color();
  for (const [key, c] of cells) {
    const lods = [0, 1, 2].map(() => []); TREEPOS.set(key, c.near);
    for (const [sp, list] of Object.entries(c.by)) { const n = list.length, mats = new Float32Array(n * 16), cols = new Float32Array(n * 3), white = new Float32Array(n * 3).fill(1);
      list.forEach(([x, y, z, h, w, a, col], j) => { M.compose(P.set(x, y - 0.12, z), q.setFromAxisAngle(up, a), S.set(h * w, h * 1.04, h * w)).toArray(mats, j * 16); K.setRGB(...col).toArray(cols, j * 3); });
      const im = new THREE.InstancedBufferAttribute(mats, 16), ic = new THREE.InstancedBufferAttribute(cols, 3), iw = new THREE.InstancedBufferAttribute(white, 3); let sphere = null;
      kit[sp].lods.forEach((l, i) => l.parts.forEach(p => { const m = new THREE.InstancedMesh(p.geometry, p.material, n); m.instanceMatrix = im; m.instanceColor = p.material.alphaTest > 0 ? ic : iw; m.castShadow = m.receiveShadow = true; m.visible = false; if (!sphere) { m.computeBoundingSphere(); sphere = m.boundingSphere; } m.boundingSphere = sphere; lods[Math.min(i, 2)].push(m); A.group.add(m); })); }
    groves.push({ c: c.c, lods, est: c.est });
  }
}

// ---------------------------------------------------------------- water: lakes (levels read from the elevation data) and the distant sea
const water = []; let sky;
function waterMaterial(lake, ) {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: true, side: THREE.DoubleSide,
    uniforms: { uTime: { value: 0 }, uCurv: { value: CURV }, uCurvC: curvC, uCam: { value: new THREE.Vector3() }, uShore: { value: null }, uShoreRect: { value: new THREE.Vector4(0, 0, 1, 1) }, uShoreMax: { value: 400 }, uPix: { value: 0.0005 }, uSunC: { value: new THREE.Vector3(SUN_COLOR.r, SUN_COLOR.g, SUN_COLOR.b).multiplyScalar(SUN_POWER) } },
    vertexShader: 'uniform float uCurv; uniform vec2 uCurvC; varying vec3 vWp; void main(){ vec4 wp = modelMatrix * vec4(position, 1.0); vWp = wp.xyz; wp.y -= dot(wp.xz - uCurvC, wp.xz - uCurvC) * uCurv; gl_Position = projectionMatrix * viewMatrix * wp; }',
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
        vec3 deep = ${lake ? 'vec3(0.006, 0.030, 0.030), shal = vec3(0.022, 0.085, 0.070)' : 'vec3(0.006, 0.040, 0.066), shal = vec3(0.030, 0.150, 0.150)'}; vec3 body = mix(shal, deep, smoothstep(20.0, 330.0, sd)) * (1.0 + 1.6 * max(g.y, 0.0));
        vec3 col = mix(body * 1.5, skyc, fres) + spec;
        // over the photographed surf keep the photo and add only the reflections
        float a = smoothstep(70.0, 235.0, sd);
        ${lake ? '' : `if (uShoreMax > 401.0) { float e = min(max(min(p.x + 768.0, 2208.0 - p.x), min(p.x - 3228.0, 5206.0 - p.x)), 1.6 * (742.0 - p.y)); a = mix(smoothstep(25.0, 95.0, sd), a, smoothstep(0.0, 260.0, e)); }`} /* where the survey photo with its surf ends, hand over to the drawn sea */ col = mix(skyc * fres + spec * 0.35, col, a); float alpha = mix(clamp(fres * 0.9, 0.0, 1.0), 1.0, a);
        gl_FragColor = vec4(mix(col / max(alpha, 0.05), col, a), alpha);
      }` });
}
function buildSea() {
  const rings = 90, segs = 96, pos = [], idx = [];
  for (let r = 0; r <= rings; r++) { const rr = 420000 * Math.pow(r / rings, 3.0); for (let s = 0; s < segs; s++) { const a = s / segs * Math.PI * 2; pos.push(Math.cos(a) * rr, 0, Math.sin(a) * rr); } }
  for (let r = 0; r < rings; r++) for (let s = 0; s < segs; s++) { const a = r * segs + s, b = r * segs + (s + 1) % segs, c = a + segs, d = b + segs; idx.push(a, b, c, b, d, c); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); const m = waterMaterial(false); water.push(m);
  const sea = new THREE.Mesh(g, m); sea.frustumCulled = false; sea.renderOrder = 4; A.group.add(sea); A.sea = sea; return m;
}
async function buildShore(m) {
  const sh = await fetch(A.build + 'shore.json').then(r => r.json()), t = await new Promise(r => texLoader.load(A.build + 'shore.png', r)); t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false;
  m.uniforms.uShore.value = t; m.uniforms.uShoreRect.value.set(...sh.rect); m.uniforms.uShoreMax.value = sh.max + 2;
}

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
    v.set(p.x, p.y - drop(p.x, p.z), p.z).project(cam);
    const sx = (v.x * 0.5 + 0.5) * W, sy = (-v.y * 0.5 + 0.5) * H;
    const show = v.z < 1 && p.alpha > 0.01;
    el.style.display = show ? 'flex' : 'none';
    el.style.left = sx + 'px'; el.style.top = (sy + (p.down ? -13 : 13)) + 'px';
    el.style.opacity = p.alpha;
    el.querySelector('.stem').style.height = Math.round((p.stem || 120) * Math.min(1, p.alpha * 1.4)) + 'px';
  }
  for (const id in pinEls) if (!used.has(id)) pinEls[id].style.display = 'none';
}

// an area on the ground: its outline runs round once (draw 0..1), then the inside lights up (fill 0..1)
const areaPts = {};
function setAreas(list, cam) {
  const el = $('areas'); if (!list.length) { if (el.firstChild) el.innerHTML = ''; return; } let svg = '', labs = '';
  const v = new THREE.Vector4(), clip = new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), scr = q => [(q.x / q.w * .5 + .5) * W, (-q.y / q.w * .5 + .5) * H], N = 5;
  for (const a of list) {
    const P = areaPts[a.id] ??= a.ring.map(([x, z]) => [x, Math.max(groundHeight(x, z), 0) + 2, z]), Q = P.map(([x, y, z]) => new THREE.Vector4(x, y - drop(x, z), z, 1).applyMatrix4(clip)), out = [];
    Q.forEach((q, i) => { const r = Q[(i + 1) % Q.length]; if (q.w > N) out.push(scr(q)); if ((q.w > N) !== (r.w > N)) out.push(scr(q.clone().lerp(r, (N - q.w) / (r.w - q.w)))); });
    if (out.length < 3) continue; const d = 'M' + out.map(p => p.map(c => c.toFixed(1)).join(',')).join('L') + 'Z', line = (c, w) => `<path d="${d}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" pathLength="1" stroke-dasharray="${a.draw >= 1 ? 'none' : `${a.draw} 2`}"/>`;
    svg += `<g opacity="${a.alpha}"><path d="${d}" fill="#ffd400" opacity="${((a.op ?? .40) * a.fill).toFixed(3)}"/>${line('#111', 15)}${line('#ffd400', 8)}</g>`;
    const [x, z] = a.at; v.set(x, Math.max(groundHeight(x, z), 0) - drop(x, z), z, 1).applyMatrix4(clip); if (v.w > N) { const p = scr(v); labs += `<div class="alab${a.big ? ' big' : ''}" style="left:${p[0].toFixed(1)}px;top:${p[1].toFixed(1)}px;opacity:${a.alpha * a.fill};transform:translate(-50%,-50%) scale(${(.8 + .2 * a.fill).toFixed(3)})">${a.html}</div>`; }
  }
  el.innerHTML = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">${svg}</svg>${labs}`;
}

// the full-screen map of Japan between the regions: m = { k: how far it is open, view: [x, y, height], line: [[spot, spot, 0..1]], hot: prefectures, spots }
const MCOL = { kanagawa: '#ffd400', hiroshima: '#ff3b30', akita: '#2f8fe0' };
function setMap(m) {
  const el = $('jmap'), on = !!m && m.k > .002; el.style.display = on ? 'block' : 'none'; if (!on) return;
  if (!el.firstChild) { const S = JAPAN.spots; el.innerHTML = `<svg viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice"><path d="${JAPAN.land}" fill="#f4efe2" stroke="#0b2f49" stroke-width="3" vector-effect="non-scaling-stroke"/>${Object.entries(JAPAN.pref).map(([n, d]) => `<path id="p_${n}" d="${d}" fill="${MCOL[n]}" stroke="#111" stroke-width="4" vector-effect="non-scaling-stroke"/>`).join('')}<g id="mL"></g><g id="mS"></g></svg><div id="mT"></div>`; }
  el.style.clipPath = m.k >= 1 ? 'none' : `circle(${(m.k * 1115).toFixed(1)}px at 50% 50%)`;
  const [cx, cy, h] = m.view, u = h / 1080, v = [cx - h * 8 / 9, cy - h / 2, h * 16 / 9, h]; el.querySelector('svg').setAttribute('viewBox', v.map(q => q.toFixed(3)).join(' '));
  for (const n in JAPAN.pref) $('p_' + n).style.opacity = m.hot?.[n] ?? 0;
  $('mL').innerHTML = (m.line || []).filter(l => l[2] > .001).map(([a, b, k]) => { const p = JAPAN.spots[a], q = JAPAN.spots[b], c = [(p[0] + q[0]) / 2 + (q[1] - p[1]) * .22, (p[1] + q[1]) / 2 - Math.abs(q[0] - p[0]) * .22], at = t => [0, 1].map(i => (1 - t) ** 2 * p[i] + 2 * t * (1 - t) * c[i] + t * t * q[i]), P = [...Array(41).keys()].map(i => at(k * i / 40).map(z => z.toFixed(2)).join(',')).join(' '), e = at(k);
    return `<polyline points="${P}" fill="none" stroke="#111" stroke-width="${17 * u}" stroke-linecap="round"/><polyline points="${P}" fill="none" stroke="#ff3b30" stroke-width="${10 * u}" stroke-linecap="round"/><circle cx="${e[0]}" cy="${e[1]}" r="${15 * u}" fill="#fff" stroke="#111" stroke-width="${6 * u}"/>`; }).join('');
  const NAME = { shonan: ['Shonan', '湘南'], hiroshima: ['Hiroshima', '広島'], noshiro: ['Noshiro, Akita', '秋田・能代'] };
  $('mS').innerHTML = Object.entries(m.spots || {}).filter(([, a]) => a > .01).map(([n, a]) => { const [x, y] = JAPAN.spots[n]; return `<circle cx="${x}" cy="${y}" r="${(20 + 50 * ((m.t * 1.1) % 1)) * u}" fill="none" stroke="#ff3b30" stroke-width="${6 * u}" opacity="${a * (1 - (m.t * 1.1) % 1)}"/><circle cx="${x}" cy="${y}" r="${15 * u}" fill="#ffd400" stroke="#111" stroke-width="${6 * u}" opacity="${a}"/>`; }).join('');
  $('mT').innerHTML = Object.entries(m.spots || {}).filter(([, a]) => a > .01).map(([n, a]) => { const [x, y] = JAPAN.spots[n], X = (x - v[0]) / v[2] * 1920, Y = (y - v[1]) / h * 1080, left = n === 'hiroshima'; return `<div class="ml" style="opacity:${a};left:${X + (left ? -34 : 34)}px;top:${Y}px;transform:translate(${left ? '-100%' : '0'},-50%)">${NAME[n][0]}<span class="ja">${NAME[n][1]}</span></div>`; }).join('') + (m.note ? `<div class="mn" style="opacity:${m.noteA ?? 1}">${m.note}</div>` : '');
}
// a fact beside the picture: big figure, small words
function setFact(f) { const el = $('fact'); el.style.display = f ? 'block' : 'none'; if (!f) return; const h = `<b>${f.big}</b><span>${f.small}</span>`; if (el.dataset.h !== h) { el.dataset.h = h; el.innerHTML = h; } el.style.opacity = f.alpha; el.style.transform = `translateX(${(1 - f.alpha) * 46}px)`; }
// the ten stops as a row of dots
function setDots(n, a) { const el = $('dots'); el.style.opacity = a; if (el.dataset.n === String(n)) return; el.dataset.n = n; el.innerHTML = [...Array(10).keys()].map(i => `<i class="${i + 1 < n ? 'done' : i + 1 === n ? 'now' : ''}">${i + 1 === n ? n : ''}</i>`).join(''); }
// a picture that fills the screen, then shrinks into the right window while the map shows the same place in the left one; a second picture may slide over the first
function setCompare(c) {
  const el = $('cmp'); el.style.display = c ? 'block' : 'none'; if (!c) return; const k = c.k, m = (a, b) => a + (b - a) * k, w = $('wr'), P = w.querySelectorAll('.p');
  Object.assign(w.style, { left: m(0, 975) + 'px', top: m(0, 235) + 'px', width: m(1920, 915) + 'px', height: m(1080, 670) + 'px' }); w.querySelector('i').style.opacity = k; el.firstChild.style.opacity = Math.min(1, k * 1.5);
  c.pics.forEach((p, i) => { const s = P[i].style; if (P[i].dataset.id !== p.id) { P[i].dataset.id = p.id; s.backgroundImage = `url(/private/${p.id}.jpg)`; s.backgroundPosition = p.at || '50% 50%'; } s.transform = i ? `translateX(${(1 - p.k) * 102}%)` : `scale(${c.zoom})`; if (!i) s.transformOrigin = c.org; }); P[1].style.display = c.pics.length > 1 && c.pics[1].k > 0 ? 'block' : 'none';
  $('tl').style.opacity = $('tr').style.opacity = Math.max(0, k * 2 - 1); $('tr').textContent = (c.pics[1]?.k > .5 ? c.pics[1] : c.pics[0]).label;
}
// the hero of the story, cut out of the supplied cover, in front of the real sea
function setHero(h) {
  const el = $('hero'); el.style.display = h ? 'block' : 'none'; if (!h) return; const near = h.k < .5, e = 1, q = h.k - .5, out = Math.max(0, (h.k - h.T + .22) / .22), n = 1 - (1 - Math.max(0, Math.min(1, q / .28))) ** 3;
  $('hfig').style.transformOrigin = '50% 12%'; $('hfig').style.transform = near ? `translate(-470px, 250px) scale(${2.15 + .3 * Math.exp(-h.k / .08) - .12 * h.k})` : `translate(${out * out * 900 - q * 12}px, 0) scale(${(q < .95 ? 1 + .14 * Math.exp(-q / .08) : 1.3 + .16 * Math.exp(-(q - .95) / .08)) + .015 * q})`; $('hname').style.opacity = near ? 0 : 1;       // the supplied picture: close, then whole
  $('hname').style.transform = `translateX(${(n - 1) * 900 - out * out * 1100 + h.k * 7}px)`;
}
// speed lines from the edges towards the middle (a new set every second frame)
function setRush(a, t) {
  const el = $('rush'); el.style.display = a > .02 ? 'block' : 'none'; if (!(a > .02)) return; let n = Math.floor(t * 15) * 7919 + 13; const r = () => { n = (n * 16807) % 2147483647; return n / 2147483647; }; let d = ''; r(); r();
  for (let i = 0; i < 64; i++) { const g = (i + r() * .9) / 64 * Math.PI * 2, c = Math.cos(g), s = Math.sin(g), a0 = .74 + r() * .34, w = .0025 + r() * .006, p = (q, k) => `${(960 + Math.cos(g + q) * 1130 * k).toFixed(0)},${(540 + Math.sin(g + q) * 760 * k).toFixed(0)}`; d += `M${p(0, a0)}L${p(-w, 1.35)}L${p(w, 1.35)}Z`; }
  el.innerHTML = `<path d="${d}" fill="#fff" opacity="${(.62 * a).toFixed(3)}"/>`;
}
function setBand(q) { const el = $('band'); el.style.display = q == null ? 'none' : 'block'; if (q != null) el.style.transform = `translateX(${(q * 3000).toFixed(0)}px)`; }      // q -1..1, 0: covers everything
// the ten stops, each a frame of this film (3d/private/tile_N.jpg, see tiles.py)
const TILES = ['Crossing', 'Station', 'Sea wall', 'Akibadai', 'Hiratsuka', 'Hiroshima', 'Ishida gym', 'Yuki Onsen', 'Noshiro', 'Kugenuma'];
async function loadTiles() { $('tiles').innerHTML = TILES.map((n, i) => `<div class="tile" style="left:${64 + i % 5 * 362}px;top:${198 + Math.floor(i / 5) * 344}px"><img src="/private/tile_${i + 1}.jpg"><b>${i + 1}</b><span>${n}</span></div>`).join(''); await Promise.all([...$('tiles').querySelectorAll('img')].map(m => m.decode().catch(() => {}))); }
function setTiles(l) { const el = $('tiles'); el.style.display = l ? 'block' : 'none'; if (l) l.forEach((k, i) => { const e = el.children[i], q = 1 - (1 - k) ** 3; e.style.opacity = k > 0 ? 1 : 0; e.style.transform = `rotate(${((i % 3) - 1) * 1.2}deg) scale(${1.55 - .55 * q})`; }); }
// a small map of Japan that keeps up with the jumps
function setMini(m) {
  const el = $('mini'); el.style.opacity = m ? m.a : 0; if (!m) return; const P = JAPAN.spots, C = [['shonan', 1], ['hiroshima', m.l1], ['noshiro', m.l2]];
  if (!el.firstChild) el.innerHTML = `<svg viewBox="205 95 350 350"><path d="${JAPAN.land}" fill="#f4efe2" stroke="#0b2f49" stroke-width="1.5"/><g id="mg"></g></svg>`;
  const arc = (a, b, k) => { const p = P[a], q = P[b], c = [(p[0] + q[0]) / 2 + (q[1] - p[1]) * .22, (p[1] + q[1]) / 2 - Math.abs(q[0] - p[0]) * .22], at = t => [0, 1].map(i => (1 - t) ** 2 * p[i] + 2 * t * (1 - t) * c[i] + t * t * q[i]).map(z => z.toFixed(1)).join(','), l = [...Array(25).keys()].map(i => at(k * i / 24)).join(' '); return k > .01 ? `<polyline points="${l}" fill="none" stroke="#111" stroke-width="9" stroke-linecap="round"/><polyline points="${l}" fill="none" stroke="#ff3b30" stroke-width="5" stroke-linecap="round"/>` : ''; };
  $('mg').innerHTML = arc('shonan', 'hiroshima', m.l1) + arc('hiroshima', 'noshiro', m.l2) + C.map(([n, k]) => `<circle cx="${P[n][0]}" cy="${P[n][1]}" r="${(11 * k).toFixed(1)}" fill="#ffd400" stroke="#111" stroke-width="4" opacity="${k}"/>`).join('');
}
const cardEls = {};
function setCards(cards) {
  for (const id in cardEls) cardEls[id].style.display = 'none';
  for (const c of cards) {
    const el = cardEls[c.id]; if (!el || el.dataset.bad) continue;
    const e = c.in; if (c.x != null) Object.assign(el.style, { left: c.x + 'px', top: c.y + 'px', width: c.w + 'px', height: c.h + 'px' }); el.style.display = 'block'; el.style.opacity = Math.min(e, c.out);
    el.style.transform = `translateX(${(1 - e) * 60}px) scale(${0.94 + 0.06 * e}) rotate(${c.tilt || 0}deg)`;
    el.firstChild.style.transform = `scale(${1.0 + 0.05 * c.k})`;
  }
}
async function loadCards(list) {                    // the pictures live in 3d/private and are simply left out when they are missing
  for (const c of list) {
    const el = cardEls[c.id] = document.createElement('div'); el.className = 'card'; el.innerHTML = `${c.draw ? '' : `<img src="/private/${c.pic || c.id}.jpg">`}${c.label ? `<div class="lb">${c.label}</div>` : ''}${c.credit ? `<div class="cr">${c.credit}</div>` : ''}`;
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
      let size = 92; const maxW = hasNum ? 900 : 1050;
      el.style.fontSize = size + 'px';
      while (el.scrollWidth > maxW && size > 50) { size -= 2; el.style.fontSize = size + 'px'; }
      fitCache[html] = size;
    }
    el.style.fontSize = fitCache[html] + 'px';
  }
}

// ---------------------------------------------------------------- camera + frame
let TL;
const drop = (x, z) => ((x - curvC.value.x) ** 2 + (z - curvC.value.y) ** 2) * CURV;
const tmpT = new THREE.Vector3();
function applyCamera(c) {
  setRegion(c.region); curvC.value.set(c.x, c.z);
  const h = rad(c.heading), p = rad(c.pitch), dir = new THREE.Vector3(Math.sin(h) * Math.cos(p), -Math.sin(p), -Math.cos(h) * Math.cos(p)); tmpT.set(c.x, c.y, c.z);
  camera.position.copy(tmpT).addScaledVector(dir, -c.dist);
  const gh = groundHeight(camera.position.x, camera.position.z), clear = c.clear ?? 12; if (camera.position.y < gh + clear) camera.position.y = gh + clear;
  camera.fov = c.fov; camera.near = Math.min(Math.max(c.dist * 0.02, 1.5), 300); camera.far = 420000;
  camera.up.set(0, 1, 0); camera.lookAt(c.x, c.y, c.z); camera.clearViewOffset(); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
}
const tiny = new THREE.WebGLRenderTarget(1, 1), blind = new THREE.PerspectiveCamera(1, 1, 0.1, 0.2); blind.position.set(0, 90000, 0); blind.lookAt(0, 1e6, 1); blind.updateMatrixWorld();
// near: something that casts a shadow is moving inside the finest map (train, gondolas); moving: the city is rising
function drawShadows(focus, dist, moving, near) {
  const dirty = fitSun(suns, focus, dist); suns[0].shadow.needsUpdate = dirty[0] || moving || near; suns[1].shadow.needsUpdate = dirty[1] || moving; suns[2].shadow.needsUpdate = dirty[2] || moving;
  if (!suns.some(l => l.shadow.needsUpdate)) return;
  window.groveLod(1); renderer.shadowMap.needsUpdate = true; renderer.setRenderTarget(tiny); renderer.render(scene, blind); renderer.shadowMap.needsUpdate = false; window.groveLod(0);
}
window.pick = (px, py) => { const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(px / W * 2 - 1, 1 - py / H * 2), camera); r.far = 400; const h = r.intersectObjects(scene.children, true).filter(q => q.object.visible)[0]; return h ? [...h.point.toArray().map(v => +v.toFixed(2)), +h.distance.toFixed(1), h.object.name] : null; };
window.renderAt = t => {
  const f0 = TL.frame(t); if (!R[window.CAM?.region || f0.cam.region]) { if (LAYER !== 'ui' || f0.pins.length || f0.areas?.length) return { skip: true }; drawUI(f0); return {}; }
  if (LAYER === '3d' && !window.CAM && (f0.cam.look || '') !== globalThis.FILM_LOOK) return { skip: true };         // this take has another light            // a chapter render that starts outside its regions
  if (window.CAM?.region) setRegion(window.CAM.region); else setRegion(f0.cam.region); if (window.CAM) { Object.assign(f0.cam, window.CAM); f0.cam.y = window.CAM.y ?? groundHeight(f0.cam.x, f0.cam.z) + (window.CAM.up || 0); if ('train' in window.CAM) { f0.trainAt = window.CAM.train; f0.live = true; } }
  applyCamera(f0.cam); renderer.info.reset();
  if (LAYER !== 'ui' && !(f0.map?.k >= 1)) draw3D(t, f0);                       // nothing to draw behind the full map
  if (LAYER !== '3d') drawUI(f0);
  return { tris: renderer.info.render.triangles, calls: renderer.info.render.calls };
};
function draw3D(t, f0) {
  const cp = camera.position, dist = f0.cam.dist, focus = new THREE.Vector3(f0.cam.x, f0.cam.y, f0.cam.z), near = f0.cam.focus;      // focus: put the finest shadows elsewhere than at the target
  if (near) focus.set(...near); else if (dist < 700) focus.addScaledVector(new THREE.Vector3(cp.x, f0.cam.y, cp.z).sub(focus), 0.18);
  const range = Math.max(6500, dist * 1.4), { city, groves, FX } = A;
  for (const m of city) { const u = m.userData, d = u.c.distanceTo(cp); m.visible = d < range && dist < 14000 && (d < 1500 || !/frame|glass|metal$|dark|wood/.test(u.slot)); m.castShadow = d < 3500 && u.slot !== 'glass'; }
  const groveLod = coarse => { for (const g of groves) { const d = Math.max(g.c.distanceTo(cp) - 40, 0), l = d > 1500 ? -1 : d < 70 ? 0 : d < 300 ? 1 : 2; g.lods.forEach((a, i) => a.forEach(m => { m.renderOrder = d * 1e-4 - 1; m.visible = i === (l < 0 ? l : Math.min(l + coarse, 2)); })); } }; window.groveLod = groveLod; groveLod(0);
  for (const k in FX) FX[k].update?.(t, f0, camera);
  drawShadows(focus, f0.cam.shadow || dist, false, f0.live);
  for (const m of water) m.uniforms.uPix.value = 2 * Math.tan(rad(f0.cam.fov / 2)) / (H * SCALE);
  film.begin();
  const HALT = [[.5, .333], [.25, .667], [.75, .111], [.125, .444], [.625, .778], [.375, .222], [.875, .556], [.0625, .889]], still = window.CAM || !(SHUTTER > 0);
  for (let i = 0; i < SUB; i++) {
    const tt = still ? t : t + ((i + .5) / SUB - .5) * SHUTTER;
    if (!still) { const f = TL.frame(tt, t); applyCamera(f.cam); for (const k in FX) FX[k].update?.(tt, f, camera); }
    const j = HALT[i % 8]; camera.setViewOffset(W * SCALE, H * SCALE, j[0] - .5 + (f0.cam.shift || 0) * W * SCALE, j[1] - .5 + (f0.cam.shiftY || 0) * H * SCALE, W * SCALE, H * SCALE); camera.updateProjectionMatrix();
    jitter.value = i; sky.material.uniforms.uTime.value = tt; for (const m of water) { m.uniforms.uTime.value = tt; m.uniforms.uCam.value.copy(camera.position); }
    film.add(scene, camera, 1 / SUB, i, f0.cam.haze ?? 1.15 - 0.55 * Math.min(1, Math.max(0, (dist - 3500) / 3000)));
  }
  film.end(EXPOSURE * (f0.cam.exp || 1)); camera.clearViewOffset(); applyCamera(f0.cam);
}
function drawUI(f) {
  setMap(f.map); setFact(f.fact); setDots(f.dots || 0, f.dots ? f.dotsA ?? 1 : 0); setCards(f.cards || []);
  $('num').style.display = f.ui.num ? 'flex' : 'none'; $('num').textContent = f.ui.num || '';
  setTitle(f.ui.title || '', !!f.ui.num);
  $('place').innerHTML = f.ui.place || ''; $('place').style.opacity = f.ui.late ?? 1;
  $('tag').style.display = f.ui.tag ? 'inline-block' : 'none'; $('tag').textContent = f.ui.tag || '';
  $('top').style.opacity = f.ui.alpha ?? 1; $('sub').innerHTML = f.sub || ''; $('credit').textContent = f.credit || '';
  const st = $('stamp'); st.style.display = f.stamp ? 'block' : 'none';
  if (f.stamp) { st.style.left = f.stamp.x ? f.stamp.x + '%' : ''; st.style.top = f.stamp.y ? f.stamp.y + '%' : ''; const q = Math.min(1, f.stamp.k / .13); st.className = f.stamp.cls; st.textContent = f.stamp.text; st.style.opacity = Math.min(1, .3 + q); st.style.transform = `translate(-50%, -50%) rotate(-7deg) scale(${1 + .75 * (1 - q) ** 2})`; }
  $('top').className = f.ui.right ? 'right' : ''; $('sub').className = f.hero ? 'left' : ''; setCompare(f.cmp); setHero(f.hero); setMini(f.mini); setRush(f.rush || 0, f.t || 0); setBand(f.band); setTiles(f.tiles);
  setAreas(f.areas || [], camera); setPins(f.pins, camera);
}
Object.assign(window, { DBG: { THREE, renderer, scene, camera, film, suns, R, region: () => A } });
window.ground = (x, z) => Math.max(groundHeight(x, z), 0) - drop(x, z);
window.projectPoint = (x, z, up = 0) => { const v = new THREE.Vector3(x, groundHeight(x, z) + up - drop(x, z), z).project(camera); return [Math.round((v.x * 0.5 + 0.5) * W), Math.round((-v.y * 0.5 + 0.5) * H), +v.z.toFixed(4)]; };
// Near-miss check for every sampled time: buildings along a few view rays, tree crowns and the ground around the camera (metres)
window.clearance = (t0, t1, dt) => {
  const rc = new THREE.Raycaster(), out = [];
  for (let t = t0; t < t1; t += dt) {
    const f0 = TL.frame(t), c = f0.cam; if (!R[c.region] || f0.map?.k >= 1) continue; setRegion(c.region); applyCamera(c); const p = camera.position, gnd = p.y + drop(p.x, p.z) - groundHeight(p.x, p.z); if (gnd > 900) continue;
    let best = 1e9; const near = A.city.filter(m => m.userData.c.distanceTo(p) < 260); for (const m of near) { m.visible = true; m.material.side = THREE.DoubleSide; }
    for (const [x, y] of [[0, 0], [-.8, 0], [.8, 0], [0, -.5], [-.8, -.8], [.8, -.8]]) { rc.setFromCamera(new THREE.Vector2(x, y), camera); rc.near = 0; rc.far = 40; const h = rc.intersectObjects(near, false)[0]; if (h) best = Math.min(best, h.distance); }
    for (const m of near) m.material.side = THREE.FrontSide;
    let tree = 1e9; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const [x, y, z, h, w] of A.treepos.get((Math.floor(p.x / CELLT) + i) + '_' + (Math.floor(p.z / CELLT) + j)) || []) tree = Math.min(tree, Math.hypot(Math.max(Math.hypot(p.x - x, p.z - z) - h * w * .5, 0), Math.max(p.y - y - h, 0)));
    if (best < 25 || tree < 9 || gnd < 6) out.push([+t.toFixed(2), `building ${best > 1e8 ? '-' : best.toFixed(1)} / tree ${tree > 1e8 ? '-' : tree.toFixed(1)} / ground ${gnd.toFixed(1)}`]);
  }
  return out;
};
window.camTest = c => { applyCamera({ fov: 42, ...c, y: c.y ?? groundHeight(c.x, c.z) }); };

async function buildRegion(name) {
  const g = new THREE.Group(); scene.add(g); A = R[name] = { name, build: `/${name}/build/`, group: g, patches: {}, stack: [], city: [], groves: [], FX: {} };
  const j = u => fetch(A.build + u).then(r => r.json()), P = PLACES[name], [sc, rest, ...sv] = await Promise.all(['scene.json', 'survey_rest.json', ...P.surveys.map(a => `survey_${a}.json`)].map(j)); A.sc = sc; A.sv = sv; A.rest = rest;
  const metas = [...Object.values(sc.patches), ...sv.map(s => ({ name: 'sv_' + s.area, prio: 5, survey: true, rect: s.rect, gw: s.gw, gh: s.gh, heights: s.heights, chunks: s.chunks }))];
  for (const m of metas) await buildPatch(m, metas);
  if (LAYER === 'ui') return;
  await buildCity(); const sea = buildSea(); if (P.shore) await buildShore(sea); buildTrees([...sv.map(s => ({ trees: s.trees })), { trees: rest.trees, est: true }]);
  const marks = await j('landmarks.json');
  A.FX = P.build({ marks, scene: g, groundHeight, polyline, patch, std, material: n => material(n), slots, sc, sv, rest });
}
async function init() {
  if (LAYER !== 'ui') { buildMaterials(); sky = makeSky(); sky.geometry.scale(1000, 1000, 1000); scene.add(sky); }
  for (const n of REGIONS) await buildRegion(n);
  const ctx = { regions: R, only: REGIONS, heightIn: (n, x, z) => { if (!R[n]) return 0; const o = A; A = R[n]; const h = groundHeight(x, z); A = o; return h; } };
  if (LAYER === '3d') $('ui').style.display = 'none';
  if (LAYER === 'ui') { $('c').style.display = 'none'; document.documentElement.style.background = document.body.style.background = 'transparent'; }
  TL = buildTimeline(ctx); window.DURATION = TL.duration; window.STILLS = TL.stills; await loadCards(TL.cards); await loadTiles();
  if (LAYER !== 'ui') for (const n of REGIONS) R[n].FX.route = buildRoute({ scene: R[n].group, legs: TL.legs(n) });
  await document.fonts.ready; const JA = 'Aあ' + [...new Set(document.documentElement.innerHTML.replace(/[\x00-\x7f]/g, '') + (TL.ja || ''))].join('');
  for (const f of ['400 60px Anton', '900 40px Inter', '800 24px Inter', '900 30px "Noto Sans JP"']) await document.fonts.load(f, JA);
  A = null; window.renderAt(0); window.ready = true;
}
init().catch(e => { window.initError = String(e && e.stack || e); console.error(e); });
