// Downtown blocks: walls and roofs from build/blocks_<area>.json, facades drawn in the shader (floors, bays, lit windows, shop fronts, plain light panels).
// Shapes, heights and roof colours come from the survey; windows, lights and panels are invented. No real sign, logo or advert is copied.
import * as THREE from 'three';
import { patch, NIGHT } from './look.js';

export const cityTime = { value: 0 }, cityOn = { value: 1 }, cityRise = { value: 1 };      // cityRise: 0 = only the ground is left, 1 = the city stands
const GLSL = `
  varying vec4 vF; varying vec4 vB; uniform float uCT, uOn;
  float hc(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  // share of [a, b] (within each period 1) that a pixel of width w covers
  float bar(float x, float a, float b, float w) { w = max(w, 1e-4); float l = x - w * .5, r = x + w * .5; float fl = floor(l), fr = floor(r); float A = fl * (b - a) + clamp(l - fl, a, b) - a, B = fr * (b - a) + clamp(r - fr, a, b) - a; return clamp((B - A) / w, 0., 1.); }
  vec3 lampTone(float r) { return r < .34 ? vec3(1.0, .66, .36) : r < .72 ? vec3(1.0, .86, .66) : vec3(.80, .92, 1.0); }`;
const COLOUR = `
  { float u = vF.x, v = vF.y, H = vB.y, seed = floor(vB.x + .5), roof = vF.w, L = vF.z, fw = length(vec2(dFdx(u), dFdy(u))), fh = length(vec2(dFdx(v), dFdy(v)));
    if (roof < .5) {
      float s1 = hc(vec2(seed, 1.7)), s2 = hc(vec2(seed, 5.1)), s3 = hc(vec2(seed, 9.4)), tall = smoothstep(48., 80., H);
      float fl = mix(3.3 + .5 * s1, 4.1, tall), bay = tall > .5 ? 1.6 + 1.2 * s2 : s1 < .45 ? 1.9 + s2 : 3.2 + 2.4 * s2;
      float y = v / fl, x = u / bay, row = floor(y), colm = floor(x), wx, wy;
      if (tall > .5) { wx = bar(x, .05, .95, fw / bay); wy = bar(y, .12, .92, fh / fl); }
      else if (s1 < .45) { wx = bar(x, .16, .84, fw / bay); wy = bar(y, .30, .80, fh / fl); }
      else { wx = bar(x, .04, .96, fw / bay); wy = bar(y, .32, .86, fh / fl); }
      float edge = smoothstep(.0, .5, min(u, L - u)), top = smoothstep(H + .1, H - 1.2, v), win = wx * wy * edge * top;
      vec3 wall = diffuseColor.rgb, glass = mix(vec3(.030, .040, .050), vec3(.05, .075, .095), tall);
      diffuseColor.rgb = mix(wall * (.86 + .14 * bar(y, .08, 1., fh / fl)), glass, win);
      // lights: whole floors are on or off in offices, single rooms elsewhere; beyond the size of a pixel they melt into their mean
      float far = smoothstep(.45, 1.5, max(fw / bay, fh / fl)), rf = hc(vec2(row, seed)), rr = hc(vec2(colm + row * 57., seed + 3.)), zone = hc(vec2(floor(colm / 6.), row + seed));
      float p = mix(.40, .60, tall) * (.55 + .75 * s3), on = tall > .5 ? step(rf * .55 + zone * .45, p) * (.35 + .65 * rr) : step(rr, p) * (.45 + .55 * hc(vec2(rr, 4.)));
      float mean = p * (tall > .5 ? .62 : .66); on = mix(on, mean, far); vec3 tone = mix(lampTone(tall > .5 ? .5 + .45 * hc(vec2(row, seed + 8.)) : hc(vec2(colm * 3. + row, seed + 6.))), vec3(1., .84, .64), far);
      vec3 E = tone * on * win * mix(1.05, .80, tall);
      // street level: shop fronts, brighter in the busy streets (vB.z)
      float cell = 4.5 + 3. * s2, k = floor(u / cell), sh = hc(vec2(k, seed + 11.)), busy = vB.z, shop = bar(u / cell, .06, .94, fw / cell) * smoothstep(.35, .7, v) * smoothstep(3.7, 3.3, v) * edge * step(6., H);
      E = mix(E, lampTone(hc(vec2(k, seed + 12.))) * (.6 + 2.0 * sh) * (.35 + 1.1 * busy), shop * step(.18, sh)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.12), shop);
      // blank light panels above the shops and thin upright ones along the corners
      float q = hc(vec2(k, seed + 21.)), band = bar(u / cell, .05, .95, fw / cell) * smoothstep(3.9, 4.1, v) * smoothstep(5.3, 5.1, v) * edge * step(8., H) * step(q, .55 * busy);
      vec3 hue = .5 + .5 * cos(6.2832 * (hc(vec2(k, seed + 22.)) + vec3(0., .33, .67))); hue = mix(hue, vec3(1.), .35); E = mix(E, hue * 1.7, band);
      float cu = min(u, L - u), side = step(u, L * .5), qq = hc(vec2(seed + side, 31.)), up = smoothstep(.7, .85, cu) * smoothstep(2.0, 1.85, cu) * smoothstep(6., 6.3, v) * smoothstep(H - 2., H - 2.4, v) * step(12., H) * step(H, 48.) * step(9., L) * step(qq, .42 * busy);
      vec3 hue2 = mix(.5 + .5 * cos(6.2832 * (hc(vec2(seed + side, 32.)) + vec3(.02, .35, .69))), vec3(1.), .30); float cut = bar(v / 2.2, .05, .95, fh / 2.2); E = mix(E, hue2 * 1.45 * cut, up);
      E += wall * vec3(1., .74, .50) * (.05 + .42 * busy) * exp(-v / 9.) * (1. - win);          // what the street throws up the walls
      totalEmissiveRadiance += E * uOn;
    } else { diffuseColor.rgb *= .8; totalEmissiveRadiance += diffuseColor.rgb * vec3(1., .8, .62) * .045 * uOn; }
  }`;
export function cityMaterial() {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .62, metalness: 0, envMapIntensity: 1.0 });
  return patch(m, { hook: { key: 'city' + NIGHT, uniforms: { uCT: cityTime, uOn: cityOn, uRise: cityRise }, vert: '\nattribute vec4 aF; attribute vec4 aB; varying vec4 vF; varying vec4 vB; uniform float uRise;',
    move: 'vF = aF; vB = aB; { float k = clamp(uRise * 1.6 - aB.w * .6, 0., 1.); wpC.y -= (1. - k) * (aB.y + 45.); if (k < .004) wpC.y -= 2000.; } ', frag: GLSL, colour: COLOUR } });
}
const lin = v => Math.pow(v / 255, 2.2);
// blocks -> one mesh per 250 m cell.  busy(x, z): 0..1, how lively the street is
export function buildBlocks(blocks, mat, busy, C = 250) {
  const cells = new Map();
  for (const b of blocks) { let x = 0, z = 0; for (const p of b.ring) { x += p[0]; z += p[1]; } x /= b.ring.length; z /= b.ring.length; const k = Math.floor(x / C) + '_' + Math.floor(z / C); let c = cells.get(k); if (!c) cells.set(k, c = { x: (Math.floor(x / C) + .5) * C, z: (Math.floor(z / C) + .5) * C, y: b.ground, list: [] }); b.c = [x, z]; c.list.push(b); }
  const out = [];
  for (const c of cells.values()) {
    const pos = [], nor = [], col = [], aF = [], aB = [], idx = []; const R = c.list;
    for (const b of R) {
      const H = b.top - b.ground, s = b.seed % 997, r = b.roof.map(lin), l = (r[0] + r[1] + r[2]) / 3, h1 = (s * 7919 % 1000) / 1000, h2 = (s * 104729 % 1000) / 1000, B = busy(b.c[0], b.c[1]), delay = h1;
      const base = [[.36, .35, .33], [.30, .29, .28], [.42, .40, .37], [.24, .22, .21], [.33, .27, .22], [.20, .21, .23]][s % 6].map(v => v * (.8 + .4 * h2)), R3 = r.map(v => Math.min(Math.max(v * 1.1, .03), .6)), hall = b.kind === 'shrine' ? 1 : 0; if (hall) { base.splice(0, 3, .15, .095, .06); R3.splice(0, 3, .13, .21, .18); }      // shrine halls: plain wood and green copper, no windows
      const n = b.ring.length;
      for (let i = 0; i < n; i++) { const [x0, z0] = b.ring[i], [x1, z1] = b.ring[(i + 1) % n], L = Math.hypot(x1 - x0, z1 - z0); if (L < .05) continue; const nx = (z1 - z0) / L, nz = -(x1 - x0) / L        , q = pos.length / 3;
        for (const [x, z, u, y] of [[x0, z0, 0, 0], [x1, z1, L, 0], [x1, z1, L, 1], [x0, z0, 0, 1]]) { const v = y ? H : -4; pos.push(x, b.ground + v, z); nor.push(nx, 0, nz); col.push(...base); aF.push(u, v, L, hall); aB.push(s, H, B, delay); }
        idx.push(q, q + 2, q + 1, q, q + 3, q + 2); }
      const v2 = b.ring.map(p => new THREE.Vector2(p[0], p[1])), q = pos.length / 3; for (const p of b.ring) { pos.push(p[0], b.top, p[1]); nor.push(0, 1, 0); col.push(...R3); aF.push(3, H, 10, 1); aB.push(s, H, B, delay); }
      for (const [i, j, k] of THREE.ShapeUtils.triangulateShape(v2, [])) { const [a, e, f] = [b.ring[i], b.ring[j], b.ring[k]], cr = (e[0] - a[0]) * (f[1] - a[1]) - (e[1] - a[1]) * (f[0] - a[0]); cr < 0 ? idx.push(q + i, q + j, q + k) : idx.push(q + i, q + k, q + j); }
    }
    const g = new THREE.BufferGeometry(); for (const [n, a, k] of [['position', pos, 3], ['normal', nor, 3], ['color', col, 3], ['aF', aF, 4], ['aB', aB, 4]]) g.setAttribute(n, new THREE.Float32BufferAttribute(a, k)); g.setIndex(idx); g.computeBoundingSphere();
    const m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true; m.userData = { c: new THREE.Vector3(c.x, c.y, c.z), slot: 'city' }; out.push(m);
  }
  return out;
}
