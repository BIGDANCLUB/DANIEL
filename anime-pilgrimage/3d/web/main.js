import * as THREE from 'three';
import { buildTimeline } from './timeline.js';
import { buildGym } from './models/gym.js';
import { buildCrossing } from './models/crossing.js';
import { buildCar } from './models/train.js';
import { buildStreet } from './models/street.js';

const W = 1080, H = 1920;
const CURV = 1 / (2 * 7.4e6);          // earth curvature drop (with standard refraction)
const BUILD = '/build/';
const SUN_AZ = 118, SUN_EL = 47;       // late-morning sun from the east-south-east

const CROSSING = { x: 1098.2, z: 378.6 };   // rail x road, from GSI vector data

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
const SCALE = Number(new URLSearchParams(location.search).get('scale') || 1);   // <1 = quick preview
renderer.setSize(W * SCALE, H * SCALE, false);
canvas.style.width = W + 'px'; canvas.style.height = H + 'px';
renderer.setPixelRatio(1);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.shadowMap.autoUpdate = true;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, W / H, 5, 400000);

const rad = d => d * Math.PI / 180;
const sunDir = new THREE.Vector3(Math.sin(rad(SUN_AZ)) * Math.cos(rad(SUN_EL)), Math.sin(rad(SUN_EL)), -Math.cos(rad(SUN_AZ)) * Math.cos(rad(SUN_EL)));
const sun = new THREE.DirectionalLight(0xfff1d8, 3.0);
sun.castShadow = true;
sun.shadow.mapSize.set(SCALE < 1 ? 2048 : 4096, SCALE < 1 ? 2048 : 4096);
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.6;
scene.add(sun, sun.target);
const hemi = new THREE.HemisphereLight(0xdcebff, 0xb5ab9c, 1.5);
scene.add(hemi);
const fill = new THREE.DirectionalLight(0xeaf2ff, 1.0);   // soft bounce from the north, so the seaward shots are not black
fill.position.set(-0.35, 0.45, -1); scene.add(fill);

// ---------------------------------------------------------------- material patching
function patch(mat, opt = {}) {
  const rects = opt.rects || [];
  const key = `p${rects.length}${opt.sea ? 's' : ''}${opt.grade ? 'g' : ''}${opt.facade ? 'f' : ''}`;
  mat.onBeforeCompile = sh => {
    sh.uniforms.uCurv = { value: CURV };
    sh.uniforms.uRects = { value: rects.length ? rects : [new THREE.Vector4()] };
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWp;\nuniform float uCurv;')
      .replace('#include <project_vertex>', `
        vec4 wpC = vec4(transformed, 1.0);
        #ifdef USE_INSTANCING
          wpC = instanceMatrix * wpC;
        #endif
        wpC = modelMatrix * wpC;
        vWp = wpC.xyz;
        wpC.y -= dot(wpC.xz, wpC.xz) * uCurv;
        vec4 mvPosition = viewMatrix * wpC;
        gl_Position = projectionMatrix * mvPosition;`);
    if (opt.facade) {
      sh.vertexShader = sh.vertexShader.replace('varying vec3 vWp;', 'varying vec3 vWp;\nattribute vec4 aFac; varying vec4 vFac;').replace('vWp = wpC.xyz;', 'vWp = wpC.xyz; vFac = aFac;');
    }
    let fs = sh.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vWp;
      uniform vec4 uRects[${Math.max(1, rects.length)}];`);
    let pre = '';
    if (rects.length) pre += `for (int i = 0; i < ${rects.length}; i++) { vec4 r = uRects[i]; if (vWp.x > r.x && vWp.x < r.z && vWp.z > r.y && vWp.z < r.w) discard; }\n`;
    if (opt.sea) pre += 'if (vWp.y < -0.8) discard;\n';
    if (opt.facade) {
      fs = fs.replace('varying vec3 vWp;', 'varying vec3 vWp; varying vec4 vFac;');
      // generic windows (illustrative, not surveyed): one row per ~2.9 m floor, faded out before they alias
      fs = fs.replace('#include <color_fragment>', `#include <color_fragment>
        {
          float floors = max(1.0, floor(vFac.w / 2.75)), fh = vFac.w / floors;
          float bays = max(1.0, floor(vFac.z / 2.9)), bw = vFac.z / bays;
          vec2 c = vec2(vFac.x / bw, vFac.y / fh), id = floor(c), f = fract(c);
          vec2 px = fwidth(vec2(vFac.x, vFac.y));
          float vis = (1.0 - smoothstep(0.35, 0.9, max(px.x, px.y))) * step(2.2, vFac.z) * step(0.0, vFac.y);
          float h1 = fract(sin(dot(id + floor(vFac.zw * 10.0), vec2(12.9898, 78.233))) * 43758.5453);
          vec2 m = vec2(f.x * bw, f.y * fh), hw = vec2(mix(0.55, 0.95, h1), 0.6), ctr = vec2(bw * 0.5, fh * 0.55);
          vec2 d = abs(m - ctr) - hw, aa = px * 0.7 + 0.004;
          float has = step(0.16, h1);
          float frame = has * (1.0 - smoothstep(0.07 - aa.x, 0.07 + aa.x, d.x)) * (1.0 - smoothstep(0.07 - aa.y, 0.07 + aa.y, d.y));
          float glass = has * (1.0 - smoothstep(-aa.x, aa.x, d.x)) * (1.0 - smoothstep(-aa.y, aa.y, d.y));
          float mull = 1.0 - smoothstep(0.03, 0.03 + aa.x, abs(m.x - ctr.x));
          vec3 gl = mix(vec3(0.030, 0.055, 0.080), vec3(0.16, 0.22, 0.27), fract(h1 * 7.3) * 0.7 + 0.3 * (m.y / fh));
          vec3 w = mix(diffuseColor.rgb, vec3(0.75), frame * 0.8);
          w = mix(w, gl, glass * (1.0 - mull * 0.85));
          diffuseColor.rgb = mix(diffuseColor.rgb, w, vis);
        }`);
    }
    fs = fs.replace('#include <map_fragment>', pre + `#include <map_fragment>
      ${opt.grade ? `{
        vec3 c = diffuseColor.rgb;
        float l = dot(c, vec3(0.299, 0.587, 0.114));
        c = mix(vec3(l), c, 1.22);                 // saturation
        c = (c - 0.18) * 1.10 + 0.18;              // contrast around mid grey
        diffuseColor.rgb = max(c, 0.0);
      }` : ''}`);
    sh.fragmentShader = fs;
  };
  mat.customProgramCacheKey = () => key;
  return mat;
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
const order = ['akiba', 'strip', 'mid', 'ring', 'far'];
export function groundHeight(x, z) {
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
    t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; res(t);
  }, undefined, rej));
}

// Under the hand-made street surfaces the photo terrain is drawn slightly lower, so it cannot poke through them.
function sink(x, z) {
  const dx = Math.abs(x - CROSSING.x), dz = z - CROSSING.z, e = v => Math.min(Math.max(v, 0), 1);
  return 0.9 * Math.min(e((90 - dx) / 6), e((dz + 92) / 6), e((34 - dz) / 8));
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
  if (meta.name === 'strip') levelTrackBed(p);
  const step = (meta.rect[2] - meta.rect[0]) / (meta.gw - 1);
  // lower-priority patches are cut away under higher-priority ones (inset so borders overlap)
  const rects = all.filter(o => o.prio > meta.prio).map(o => {
    const ins = step * 2.5;
    return new THREE.Vector4(o.rect[0] + ins, o.rect[1] + ins, o.rect[2] - ins, o.rect[3] - ins);
  });
  for (const ch of meta.chunks) {
    const [x0, z0, x1, z1] = ch.rect;
    const nx = Math.max(1, Math.round((x1 - x0) / step)), nz = Math.max(1, Math.round((z1 - z0) / step));
    const pos = new Float32Array((nx + 1) * (nz + 1) * 3), uv = new Float32Array((nx + 1) * (nz + 1) * 2);
    let k = 0, u = 0;
    for (let j = 0; j <= nz; j++) for (let i = 0; i <= nx; i++) {
      const x = x0 + (x1 - x0) * i / nx, z = z0 + (z1 - z0) * j / nz;
      pos[k++] = x; pos[k++] = sampleGrid(p, x, z) - (meta.prio >= 3 ? sink(x, z) : 0); pos[k++] = z;
      uv[u++] = i / nx; uv[u++] = 1 - j / nz;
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
    const tex = texCache[ch.tex] = await loadTex(BUILD + ch.tex);
    const mat = patch(new THREE.MeshLambertMaterial({ map: tex }), { rects, sea: meta.prio <= 1, grade: true });
    const mesh = new THREE.Mesh(g, mat);
    mesh.receiveShadow = true;
    mesh.castShadow = meta.prio >= 3;
    scene.add(mesh);
  }
}

// ---------------------------------------------------------------- buildings
const buildingMeshes = [];
const texCache = {};
async function buildBuildings(groups) {
  const wallMat = patch(new THREE.MeshLambertMaterial({ vertexColors: true }), { facade: true });
  for (const grp of groups) {
    await Promise.all(grp.walls.map(async b => {
      const buf = await (await fetch(BUILD + b.file)).arrayBuffer();
      let o = 0;
      const pos = new Float32Array(buf, o, b.nv * 3); o += b.nv * 12;
      const nor = new Float32Array(buf, o, b.nv * 3); o += b.nv * 12;
      const col = new Float32Array(buf, o, b.nv * 3); o += b.nv * 12;
      const fac = new Float32Array(buf, o, b.nv * 4); o += b.nv * 16;
      const idx = new Uint32Array(buf, o, b.ni);
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
      g.setAttribute('color', new THREE.BufferAttribute(col, 3));
      g.setAttribute('aFac', new THREE.BufferAttribute(fac, 4));
      g.setIndex(new THREE.BufferAttribute(idx, 1));
      g.computeBoundingSphere();
      const m = new THREE.Mesh(g, wallMat);
      m.castShadow = m.receiveShadow = true;
      m.userData.center = new THREE.Vector3(...b.center);
      buildingMeshes.push(m); scene.add(m);
    }));
    for (const r of grp.roofs) {
      const buf = await (await fetch(BUILD + r.file)).arrayBuffer();
      let o = 0;
      const pos = new Float32Array(buf, o, r.nv * 3); o += r.nv * 12;
      const uv = new Float32Array(buf, o, r.nv * 2); o += r.nv * 8;
      const idx = new Uint32Array(buf, o, r.ni);
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
      g.setIndex(new THREE.BufferAttribute(idx, 1));
      const n = new Float32Array(r.nv * 3); for (let i = 1; i < n.length; i += 3) n[i] = 1;
      g.setAttribute('normal', new THREE.BufferAttribute(n, 3));
      g.computeBoundingSphere();
      const m = new THREE.Mesh(g, patch(new THREE.MeshLambertMaterial({ map: texCache[r.tex] }), { grade: true }));
      m.castShadow = m.receiveShadow = true;
      m.userData.roof = true;
      buildingMeshes.push(m); scene.add(m);
    }
  }
}

// ---------------------------------------------------------------- sky + sea
function buildSky() {
  const g = new THREE.SphereGeometry(350000, 32, 16);
  const m = new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, depthTest: false,
    vertexShader: 'varying vec3 vD; void main(){ vD = normalize(position); vec4 p = viewMatrix * vec4(position, 0.0); gl_Position = projectionMatrix * vec4(p.xyz, 1.0); }',
    fragmentShader: `varying vec3 vD;
      void main(){
        float h = clamp(vD.y, -0.05, 1.0);
        vec3 zen = vec3(0.10, 0.36, 0.80), hor = vec3(0.56, 0.78, 0.97);
        vec3 c = mix(hor, zen, pow(smoothstep(0.0, 0.75, h), 0.55));
        gl_FragColor = vec4(c, 1.0);
        #include <colorspace_fragment>
      }` });
  const sky = new THREE.Mesh(g, m); sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky);
}

let waterMat;
function buildSea() {
  // radial grid: dense near the origin, sparse far away (needs vertices for the curvature drop)
  const rings = 90, segs = 96, pos = [], idx = [];
  for (let r = 0; r <= rings; r++) {
    const rr = 300000 * Math.pow(r / rings, 3.0);
    for (let s = 0; s < segs; s++) { const a = s / segs * Math.PI * 2; pos.push(Math.cos(a) * rr, 0, Math.sin(a) * rr); }
  }
  for (let r = 0; r < rings; r++) for (let s = 0; s < segs; s++) {
    const a = r * segs + s, b = r * segs + (s + 1) % segs, c = a + segs, d = b + segs;
    idx.push(a, c, b, b, c, d);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  waterMat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide,
    uniforms: { uTime: { value: 0 }, uCurv: { value: CURV }, uSun: { value: sunDir }, uCam: { value: new THREE.Vector3() }, uShore: { value: null }, uShoreRect: { value: new THREE.Vector4(0, 0, 1, 1) }, uShoreMax: { value: 400 } },
    vertexShader: `uniform float uCurv; varying vec3 vWp;
      void main(){ vec4 wp = modelMatrix * vec4(position, 1.0); vWp = wp.xyz; wp.y -= dot(wp.xz, wp.xz) * uCurv; gl_Position = projectionMatrix * viewMatrix * wp; }`,
    fragmentShader: `uniform float uTime; uniform vec3 uSun; uniform vec3 uCam; varying vec3 vWp; uniform sampler2D uShore; uniform vec4 uShoreRect; uniform float uShoreMax;
      float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      // value noise with analytic gradient: returns (value, d/dx, d/dy)
      vec3 noised(vec2 x){
        vec2 i = floor(x), f = fract(x);
        vec2 u = f * f * (3.0 - 2.0 * f), du = 6.0 * f * (1.0 - f);
        float a = hash(i), b = hash(i + vec2(1.0, 0.0)), c = hash(i + vec2(0.0, 1.0)), d = hash(i + vec2(1.0, 1.0));
        return vec3(a + (b - a) * u.x + (c - a) * u.y + (a - b - c + d) * u.x * u.y,
                    du * (vec2(b - a, c - a) + (a - b - c + d) * u.yx));
      }
      void main(){
        vec3 toCam = uCam - vWp; float dist = length(toCam); vec3 V = toCam / dist;
        vec2 p = vWp.xz; vec2 g = vec2(0.0);
        // pixel footprint on the water (grows fast at grazing angles): drop detail smaller than that
        float foot = dist * dist * 0.00045 / max(abs(uCam.y), 20.0) + dist * 0.0006;
        float len = 7.0, amp = 0.030;
        mat2 rot = mat2(0.8, -0.6, 0.6, 0.8);
        vec2 q = p;
        for (int i = 0; i < 6; i++) {
          float fade = clamp(len / (foot * 5.0) - 0.4, 0.0, 1.0);
          vec2 drift = vec2(0.35, -1.0) * uTime * (0.9 + 0.5 * float(i));
          vec3 n = noised((q + drift) / len * vec2(1.0, 2.2));     // stretched: crests run roughly east-west
          g += n.yz * vec2(1.0, 2.2) / len * amp * len * fade;
          q = rot * q; len *= 2.1; amp *= 0.78;
        }
        vec3 N = normalize(vec3(-g.x, 1.0, -g.y));
        float fres = 0.03 + 0.97 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
        vec3 deep = vec3(0.012, 0.165, 0.30), shallow = vec3(0.03, 0.30, 0.40);
        vec3 base = mix(deep, shallow, clamp(N.x * 2.0 + 0.5, 0.0, 1.0) * 0.35);
        vec3 skyc = mix(vec3(0.56, 0.78, 0.97), vec3(0.16, 0.42, 0.82), clamp(reflect(-V, N).y * 1.6, 0.0, 1.0));
        vec3 col = mix(base, skyc, fres * 0.85);
        float spec = pow(max(dot(reflect(-uSun, N), V), 0.0), 220.0);
        col += vec3(1.0, 0.95, 0.85) * spec * 1.2;
        // distance from the shoreline (metres); outside the detailed strip treat as open sea
        vec2 suv = (vWp.xz - uShoreRect.xy) / (uShoreRect.zw - uShoreRect.xy);
        float sd = uShoreMax;
        if (suv.x > 0.0 && suv.x < 1.0 && suv.y > 0.0 && suv.y < 1.0) sd = texture2D(uShore, vec2(suv.x, 1.0 - suv.y)).r * uShoreMax;
        float shal = 1.0 - smoothstep(0.0, 260.0, sd);
        col = mix(col, mix(col, vec3(0.10, 0.52, 0.56), 0.55), shal * (1.0 - fres));
        float alpha = mix(0.38, 1.0, smoothstep(4.0, 150.0, sd));
        alpha = max(alpha, fres * 0.9);
        gl_FragColor = vec4(col, alpha);
        #include <colorspace_fragment>
      }` });
  const sea = new THREE.Mesh(g, waterMat); sea.frustumCulled = false; sea.renderOrder = 5; scene.add(sea);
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
          gl_FragColor = vec4(c, a);
          #include <colorspace_fragment>
        }` });
    const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = order; scene.add(mesh); return m;
  };
  railOutline = mk(0x111111, 1.55, 1.2, 10);
  railMat = mk(0xffc400, 1.0, 1.4, 11);
}

let train;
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
  const lam = c => new THREE.MeshLambertMaterial({ color: c });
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
  const bed = lam(0x7b6a5c), rail = lam(0xa08f80), wood = lam(0x54443a), M = new THREE.Matrix4(), q = [];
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
  let base = 0; const pts = [[0, 0], [30, -25], [-27, 20], [-3, 90], [50, 68]];
  for (const [x, z] of pts) base += groundHeight(g.x + x, g.z + z) / pts.length;
  const gym = adopt(buildGym()); gym.position.set(g.x, base, g.z); scene.add(gym);

  const y0 = enoden.at(enoden.nearest(CROSSING.x, CROSSING.z)).y;
  const groundAt = (x, z) => groundHeight(CROSSING.x + x, CROSSING.z + z) - y0;
  const c = adopt(buildCrossing(groundAt)); c.position.set(CROSSING.x, y0 + 0.05, CROSSING.z); scene.add(c); detail.push(c);
  const st = adopt(buildStreet(groundAt)); st.position.copy(c.position); scene.add(st); detail.push(st);
}

// ---------------------------------------------------------------- highlight ring (photo area etc.)
let ring;
function buildRing() {
  const g = new THREE.RingGeometry(0.78, 1.0, 64); g.rotateX(-Math.PI / 2);
  ring = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0xffd400, transparent: true, depthTest: false, side: THREE.DoubleSide }));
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
  const clear = c.dist < 200 ? 5 : 12;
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
  // shadow box follows the target
  const S = Math.min(Math.max(c.dist * 0.85, 110), 5000);
  const sc = sun.shadow.camera;
  sc.left = -S; sc.right = S; sc.top = S; sc.bottom = -S; sc.near = 100; sc.far = S * 6 + 4000; sc.updateProjectionMatrix();
  sun.target.position.set(c.x, c.y, c.z);
  sun.position.copy(sun.target.position).addScaledVector(sunDir, S * 3 + 2000);
  sun.target.updateMatrixWorld();
  return S;
}

window.renderAt = t => {
  const f = TL.frame(t);
  if (window.CAM) { Object.assign(f.cam, window.CAM); f.cam.y = groundHeight(f.cam.x, f.cam.z) + (window.CAM.up || 0); }
  applyCamera(f.cam);
  // buildings only where they matter
  const maxD = Math.max(2500, f.cam.dist * 3.2);
  for (const m of buildingMeshes) m.visible = f.cam.dist < 9000 && (m.userData.roof || m.userData.center.distanceTo(tmpT) < maxD + 700);
  // rail ribbon
  const w = Math.min(Math.max(f.cam.dist * 0.0075, 2.6), 150) * (f.railWidth ?? 1);
  for (const m of [railMat, railOutline]) { m.uniforms.uWidth.value = w; m.uniforms.uTime.value = t; m.uniforms.uOpacity.value = f.rail; }
  railMat.visible = railOutline.visible = f.rail > 0.01;
  for (const o of detail) o.visible = f.cam.dist < 2500;
  // train
  train.visible = f.train != null && f.cam.dist < 4000;
  if (f.train != null) placeTrain(f.train);
  // ring
  ring.visible = !!f.ring;
  if (f.ring) { ring.position.set(f.ring.x, f.ring.y + 1.5, f.ring.z); ring.scale.setScalar(f.ring.r); ring.material.opacity = f.ring.alpha; }
  waterMat.uniforms.uTime.value = t;
  waterMat.uniforms.uCam.value.copy(camera.position);
  renderer.render(scene, camera);
  // UI
  $('num').style.display = f.ui.num ? 'flex' : 'none'; $('num').textContent = f.ui.num || '';
  setTitle(f.ui.title || '', !!f.ui.num);
  $('place').innerHTML = f.ui.place || '';
  $('tag').style.display = f.ui.tag ? 'inline-block' : 'none'; $('tag').textContent = f.ui.tag || '';
  $('top').style.opacity = f.ui.alpha ?? 1;
  $('sub').innerHTML = f.sub || '';
  $('credit').textContent = f.credit || '';
  setPins(f.pins, camera);
  return { tris: renderer.info.render.triangles, calls: renderer.info.render.calls };
};

window.projectPoint = (x, z, up = 0) => {
  const v = new THREE.Vector3(x, groundHeight(x, z) + up - (x * x + z * z) * CURV, z).project(camera);
  return [Math.round((v.x * 0.5 + 0.5) * W), Math.round((-v.y * 0.5 + 0.5) * H), +v.z.toFixed(4)];
};
// Near-miss check: closest building/terrain hit along a few view rays, for every sampled time (metres)
window.clearance = (t0, t1, dt) => {
  const rc = new THREE.Raycaster(), out = [], d = new THREE.Vector3();
  const near = buildingMeshes.filter(m => { m.geometry.boundingSphere || m.geometry.computeBoundingSphere(); return true; });
  for (let t = t0; t < t1; t += dt) {
    const c = TL.frame(t).cam; if (c.dist > 900) continue;
    applyCamera(c); let best = 1e9;
    for (const [x, y] of [[0, 0], [-.8, 0], [.8, 0], [0, -.5], [-.8, -.8], [.8, -.8]]) {
      rc.setFromCamera(new THREE.Vector2(x, y), camera); rc.far = 40; rc.near = 0;
      for (const m of near) m.material.side = THREE.DoubleSide;
      const h = rc.intersectObjects(near, false)[0]; if (h) best = Math.min(best, h.distance);
    }
    for (const m of near) m.material.side = THREE.FrontSide;
    if (best < 40) out.push([+t.toFixed(2), +best.toFixed(1)]);
  }
  return out;
};
window.camTest = c => { applyCamera({ fov: 42, ...c, y: c.y ?? groundHeight(c.x, c.z) }); };

async function init() {
  const sc = await (await fetch(BUILD + 'scene.json')).json();
  const metas = Object.values(sc.patches);
  buildSky();
  enoden = polyline(sc.rail.enoden[0]);
  for (const m of metas) await buildPatch(m, metas);
  await buildBuildings(Object.values(sc.buildings));
  buildSea(); buildRail(sc.rail.enoden); buildTrain(); buildModels(sc.sites); buildTrack(); buildRing();
  const sh = sc.patches.strip.shore;
  if (sh) {
    const t = await new Promise(r => texLoader.load(BUILD + sh.file, r));
    t.minFilter = t.magFilter = THREE.LinearFilter; t.generateMipmaps = false;
    waterMat.uniforms.uShore.value = t; waterMat.uniforms.uShoreRect.value.set(...sh.rect); waterMat.uniforms.uShoreMax.value = sh.max;
  }
  TL = buildTimeline(sc, { groundHeight, enoden });
  window.DURATION = TL.duration; window.STILLS = TL.stills;
  await document.fonts.ready;
  for (const f of ['400 60px Anton', '900 40px Inter', '800 24px Inter', '900 30px "Noto Sans JP"']) await document.fonts.load(f, 'Aあ鎌倉高校前駅江の島秋葉台文化体育館鵠沼海岸県立踏切');
  window.renderAt(0);
  window.ready = true;
}
init().catch(e => { window.initError = String(e && e.stack || e); console.error(e); });
