// 四角の網目だけを見せる（参考動画の青い網目の場面と同じ見せ方）。GLB の三角は、続いた2枚が1辺を共有していれば、元は四角。その対角線をかくす。
import * as T from 'three'
export function quads(g) { // → { hide: 三角ごとのかくす辺, quads, tris }
  const I = g.index, n = (I ? I.count : g.attributes.position.count) / 3, P = g.attributes.position, key = (i) => { const v = I ? I.getX(i) : i; return v }, hide = new Int8Array(n).fill(-1); let q = 0, t = 0
  for (let i = 0; i < n; i++) {
    const a = [0, 1, 2].map((k) => key(i * 3 + k)); if (i + 1 < n) { const b = [0, 1, 2].map((k) => key(i * 3 + 3 + k)), s = a.filter((v) => b.includes(v)); if (s.length === 2) { hide[i] = a.findIndex((v) => !s.includes(v)); hide[i + 1] = b.findIndex((v) => !s.includes(v)); q++; i++; continue } } t++
  } return { hide, quads: q, tris: t }
}
export function wire(root, { base = '#dfe7f7', line = '#26345f', width = 1.1 } = {}) {
  const L = []; let Q = 0, R = 0; root.traverse((o) => { if (o.isMesh && !o.userData.line) L.push(o) }); root.traverse((o) => { if (o.userData.line) o.visible = false })
  for (const o of L) {
    const { hide, quads: q, tris } = quads(o.geometry); Q += q; R += tris; const g = o.geometry.toNonIndexed(), n = g.attributes.position.count, b = new Float32Array(n * 3); for (let i = 0; i < n; i++) { b[i * 3 + i % 3] = 1; const h = hide[Math.floor(i / 3)]; if (h >= 0) b[i * 3 + h] = 1 } g.setAttribute('bc', new T.BufferAttribute(b, 3)); g.morphAttributes = g.morphAttributes ?? {}
    const m = new T.MeshStandardMaterial({ color: base, roughness: .75, side: T.DoubleSide }); m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 bc; varying vec3 vB;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvB = bc;'); s.uniforms.uL = { value: new T.Color(line) }; s.uniforms.uWd = { value: width }; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vB; uniform vec3 uL; uniform float uWd;').replace('#include <opaque_fragment>', 'vec3 fw = fwidth(vB); vec3 e = smoothstep(fw * (uWd - .5), fw * (uWd + .5), vB); outgoingLight = mix(uL, outgoingLight, .12 + .88 * min(min(e.x, e.y), e.z));\n#include <opaque_fragment>') }
    o.geometry = g; o.material = m
  } return { quads: Q, tris: R }
}
// 部品（つながったかたまり）を数える。同じ位置の頂点は1つとみなす
export function parts(root) {
  const out = {}; root.traverse((o) => { if (!o.isMesh || o.userData.line) return; const g = o.geometry, P = g.attributes.position, I = g.index, m = new Map(), id = new Int32Array(P.count); for (let i = 0; i < P.count; i++) { const k = [P.getX(i), P.getY(i), P.getZ(i)].map((v) => Math.round(v * 1e5)).join(); if (!m.has(k)) m.set(k, m.size); id[i] = m.get(k) }
    const p = Int32Array.from({ length: m.size }, (_, i) => i), f = (x) => { while (p[x] !== x) x = p[x] = p[p[x]]; return x }; const n = I ? I.count : P.count; for (let i = 0; i < n; i += 3) { const v = [0, 1, 2].map((k) => f(id[I ? I.getX(i + k) : i + k])); p[v[1]] = v[0]; p[f(v[2])] = f(v[0]) } const s = new Set(); for (let i = 0; i < n; i++) s.add(f(id[I ? I.getX(i) : i]))
    const { quads: q, tris } = quads(g), k = [o.material].flat()[0].name || o.name, r = out[k] ??= { 部品: 0, 四角: 0, 三角: 0 }; r.部品 += s.size; r.四角 += q; r.三角 += tris }); const T0 = Object.values(out).reduce((a, r) => ({ 部品: a.部品 + r.部品, 四角: a.四角 + r.四角, 三角: a.三角 + r.三角 }), { 部品: 0, 四角: 0, 三角: 0 }); return { 合計: T0, ...out }
}
