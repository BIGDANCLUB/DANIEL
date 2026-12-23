// The fictional fortress city: a wave crosses the real Sengokuhara plain, houses and trees go down, streets appear, towers rise.
// Generic buildings of our own (models/city.js); nothing is copied from the series.
import * as THREE from 'three';
import { buildTowerKit, buildShaftRing } from './models/city.js';

const C = [-2200, -2950], AB = [860, 1010], ROT = 0.33, PITCH = 112;        // centre, half axes (m), street direction, block size
const cr = Math.cos(ROT), sr = Math.sin(ROT);
const U = { uCityC: { value: new THREE.Vector4(C[0], C[1], AB[0], AB[1]) }, uWave: { value: 0 } };
const DECL = 'uniform vec4 uCityC; uniform float uWave; float cityE(vec2 p) { return length((p - uCityC.xy) / uCityC.zw); }';
// houses, trees: sink as the wave passes
export const cityHook = { key: 'sink', uniforms: U, vert: DECL, move: 'if (uWave > 0.0) { float e = cityE(vWp.xz); wpC.y -= 70.0 * (1.0 - smoothstep(uWave - 0.07, uWave, e)) * step(e, 1.0); }' };
// trees also shrink away between 1250 and 1500 m, where the photo of the forest takes over
export const treeHook = { ...cityHook, key: 'tree', move: `
#ifdef USE_INSTANCING
  { vec3 o = (modelMatrix * vec4(instanceMatrix[3].xyz, 1.0)).xyz; wpC.xyz = mix(o, wpC.xyz, 1.0 - smoothstep(1250.0, 1500.0, distance(cameraPosition, o))); }
#endif
` + cityHook.move };
const GROUND = { key: 'cityground', uniforms: U, frag: `${DECL}
  float cbox(float d, float w, float f) { return 1.0 - smoothstep(w - f, w + f, abs(d)); }
  vec3 cityGround(vec2 p) {
    vec2 q = mat2(${cr.toFixed(5)}, ${(-sr).toFixed(5)}, ${sr.toFixed(5)}, ${cr.toFixed(5)}) * (p - uCityC.xy), b = floor(q / ${PITCH}.0 + 0.5), c = q - b * ${PITCH}.0; float f = max(fwidth(q.x), fwidth(q.y)) * 0.7 + 0.05;
    vec2 edge = ${PITCH / 2}.0 - abs(c);                                     // distance to the middle of the nearest street
    float dv = mod(b.x + step(0.0, c.x), 4.0) < 0.5 ? 17.0 : 9.0, dh = mod(b.y + step(0.0, c.y), 4.0) < 0.5 ? 17.0 : 9.0;
    float road = max(cbox(edge.x, dv, f), cbox(edge.y, dh, f)), cross_ = cbox(edge.x, dv + 1.0, f) * cbox(edge.y, dh + 1.0, f), walk = max(cbox(edge.x, dv + 4.5, f), cbox(edge.y, dh + 4.5, f));
    float h = h21(b * 1.7 + 3.0), n = 0.86 + 0.28 * vn(p * 0.22) * (1.0 - smoothstep(0.8, 3.0, f)) + 0.06 * vn(p * 0.03);
    vec3 block = h < 0.30 ? vec3(0.070, 0.105, 0.035) : h < 0.62 ? vec3(0.24, 0.235, 0.22) : vec3(0.17, 0.172, 0.17);
    vec2 t = fract(c / 14.0) - 0.5; block = mix(block, vec3(0.045, 0.075, 0.025), smoothstep(0.42, 0.30, length(t)) * step(min(edge.x - dv, edge.y - dh), 13.0) * step(0.35, h21(floor(c / 14.0) + b * 7.0)));
    vec3 col = mix(block, vec3(0.30, 0.29, 0.275), walk); col = mix(col, vec3(0.055, 0.057, 0.062), road);
    float g = smoothstep(1.6, 0.5, f) , dash = step(0.5, fract(q.y / 10.0)), dash2 = step(0.5, fract(q.x / 10.0)), line = 0.0;
    line = max(line, cbox(edge.x, 0.22, f * .6)); line = max(line, cbox(edge.y, 0.22, f * .6)); line = max(line, cbox(edge.x - 4.5, 0.12, f * .6) * dash); line = max(line, cbox(edge.y - 4.5, 0.12, f * .6) * dash2);
    float zebra = max(cbox(edge.x, dv - .6, f) * cbox(edge.y - dh - 3.0, 1.7, f) * step(0.5, fract(q.x / 1.1)), cbox(edge.y, dh - .6, f) * cbox(edge.x - dv - 3.0, 1.7, f) * step(0.5, fract(q.y / 1.1)));
    col = mix(col, vec3(0.55), g * max(line * road * (1.0 - cross_), zebra * walk) * .85);
    return col * n;
  }`,
  colour: `if (uWave > 0.0) { float e = cityE(vWp.xz), m = (1.0 - smoothstep(uWave - 0.02, uWave - 0.012, e)) * (1.0 - smoothstep(0.985, 1.0, e)) * (1.0 - smoothstep(705.0, 712.0, vWp.y)); if (m > 0.0) diffuseColor.rgb = mix(diffuseColor.rgb, cityGround(vWp.xz), m);
    float w = uWave - e; diffuseColor.rgb += vec3(3.4, 1.7, 0.45) * exp(-w * w * 9000.0) * step(e, 1.0) * step(uWave, 1.15); }` };
export const groundHook = meta => /plain|sengo|mid/.test(meta.name) ? GROUND : undefined;

export function buildTokyo3({ scene, groundHeight, patch }) {
  const kit = buildTowerKit(), rnd = i => { const v = Math.sin(i * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); }, spots = [], done = new Set();
  for (const k of kit) for (const p of k.parts) if (!done.has(p.material)) { done.add(p.material); patch(p.material); }
  const byH = kit.map((k, i) => ({ i, h: k.height, r: Math.max(k.w, k.d) })).sort((a, b) => a.h - b.h), top = byH.length - 1; let id = 1;
  for (let a = -10; a <= 10; a++) for (let b = -10; b <= 10; b++) {
    const one = (qx, qz, e, small) => {
      const x = C[0] + qx * cr + qz * sr, z = C[1] - qx * sr + qz * cr, g = [[0, 0], [30, 30], [-30, 30], [30, -30], [-30, -30]].map(([i, j]) => groundHeight(x + i, z + j)), lo = Math.min(...g), hi = Math.max(...g); id++;
      if (hi - lo > 13 || lo > 712 || lo < 630) return;
      const r = rnd(id), v = Math.min(Math.max((1 - e) * 1.05 + (r - .5) * .55, 0), .999); let k = byH[Math.floor(v * top)].i;
      if (small) k = byH[Math.floor(rnd(id + 900) * 3)].i;
      const rot = ROT + Math.floor(rnd(id + 300) * 4) * Math.PI / 2, s = .86 + .28 * rnd(id + 600); spots.push({ k, x, z, y: lo, rot, s, e, wait: rnd(id + 77) * .9, dur: 1.5 + kit[k].height / 130 }); };
    const qx = a * PITCH, qz = b * PITCH, wx = qx * cr + qz * sr, wz = -qx * sr + qz * cr, e = Math.hypot(wx / AB[0], wz / AB[1]); if (e > .95) continue;
    const u = rnd(a * 31 + b * 57 + 500); if (e < .02) { one(0, 0, 0); spots.at(-1).k = byH[top].i; continue; }
    if (u < .10 + .22 * e) continue; if (u > .74 && e > .25) { for (const [i, j] of [[-20, -20], [20, -20], [-20, 20], [20, 20]]) if (rnd(id + 41) < .8) one(qx + i, qz + j, e, true); } else one(qx, qz, e);
  }
  const groups = kit.map((k, i) => { const list = spots.filter(s => s.k === i); return { k, list, meshes: list.length ? k.parts.map(p => { const m = new THREE.InstancedMesh(p.geometry, p.material, list.length); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; scene.add(m); return m; }) : [] }; });
  const rings = kit.map((k, i) => { const list = groups[i].list; if (!list.length) return null; const r = buildShaftRing(k.w + 2, k.d + 2); if (!done.has(r.material)) { done.add(r.material); patch(r.material); } const m = new THREE.InstancedMesh(r.geometry, r.material, list.length); m.receiveShadow = true; m.frustumCulled = false; scene.add(m); return m; });
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), S = new THREE.Vector3(), ease = x => { x = Math.min(Math.max(x, 0), 1); return x * x * x * (x * (x * 6 - 15) + 10); };
  let last = null;
  return {
    spots, count: spots.length, update(t, f) {
      const u = f.city || 0; if (u === last) return; last = u;                     // seconds since the wave started (0 = no city)
      const wave = u <= 0 ? 0 : 1.2 * (1 - (1 - Math.min(u / 2.8, 1)) ** 1.7); U.uWave.value = wave;
      groups.forEach((g, gi) => { const on = u > 0; for (const m of g.meshes) m.visible = on; if (rings[gi]) rings[gi].visible = on; if (!on) return;
        g.list.forEach((s, i) => { const at = 2.8 * (1 - (1 - Math.min(s.e / 1.2, 1)) ** (1 / 1.7)) + .25 + s.wait, r = ease((u - at) / s.dur), H = g.k.height * s.s;
          M.compose(P.set(s.x, s.y - (1 - r) * (H + 12) , s.z), Q.setFromAxisAngle(up, s.rot), S.set(1, s.s, 1)); if (r <= 0) M.makeScale(0, 0, 0); for (const m of g.meshes) m.setMatrixAt(i, M);
          M.compose(P.set(s.x, s.y + .1 - (u > at - .2 ? 0 : 4), s.z), Q, S.set(1, 1, 1)); rings[gi].setMatrixAt(i, M); });
        for (const m of [...g.meshes, rings[gi]]) m.instanceMatrix.needsUpdate = true; });
    },
    passed: (x, z) => U.uWave.value > 0 && Math.hypot((x - C[0]) / AB[0], (z - C[1]) / AB[1]) < U.uWave.value - .02,
    covers: (x, z, r) => U.uWave.value > 0 && Math.hypot((x - C[0]) / AB[0], (z - C[1]) / AB[1]) + r / AB[0] < Math.min(U.uWave.value - .08, 1),
  };
}
