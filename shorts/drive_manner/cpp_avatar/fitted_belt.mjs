// 体にそうシートベルト（ユーザー「シートベルトが服から浮いて見える　もっと体のラインにピッタリ這うイメージで」・2026-12-30）。
// 肩の後ろ A から腰のとめ具 B へ、体を平面で切り、その断面の前側にぴんと張った線（上側の凸包）を求める。くぼみは少しだけ服へ寄せる。腰のベルトは元のまま。
import * as T from 'three'
const A = [-.222, .644, -.304], B = [.235, .003, .044], WIDE = .042, LANES = 7, N = 90, LIFT = .0022, HUG = .55, SKIP = /arm|hand|thumb|index|middle|ring|little/i
export function fitBelt(W, S, hip, web) {
  const bow = (u) => -.027 * Math.exp(-((((u / len) - .27) / .22) ** 2))   // 首によらず、肩のまん中を通す
  const a = new T.Vector3(...A), b = new T.Vector3(...B), e1 = new T.Vector3(b.x - a.x, b.y - a.y, 0), len = e1.length(); e1.normalize(); const nn = new T.Vector3(0, 0, 1).cross(e1).normalize(), inv = W.matrixWorld.clone().invert(), H = new T.Vector3(...hip), v = new T.Vector3(), tri = []
  S.traverse((o) => {
    const name = o.name + ' ' + (o.parent?.name ?? ''); if (!o.isSkinnedMesh || !/Bodice|Neckband|Neck.shoulders|Belt|Skirt/.test(name) || /Inner/.test(name)) return
    const P = o.geometry.attributes.position, J = o.geometry.attributes.skinIndex, G = o.geometry.attributes.skinWeight, m = inv.clone().multiply(o.matrixWorld), Q = new Float32Array(P.count * 3), off = new Uint8Array(P.count), bad = o.skeleton.bones.map((q) => SKIP.test(q.name))
    for (let i = 0; i < P.count; i++) { o.getVertexPosition(i, v); v.applyMatrix4(m).sub(H); Q.set([v.x, v.y, v.z], i * 3); let s = 0; for (let k = 0; k < 4; k++) if (bad[J.getComponent(i, k)]) s += G.getComponent(i, k); off[i] = s > .45 ? 1 : 0 }
    const I = o.geometry.index; for (let i = 0; i < I.count; i += 3) { const t = [I.getX(i), I.getX(i + 1), I.getX(i + 2)]; if (t.some((k) => off[k])) continue; tri.push(t.map((k) => { const x = Q[k * 3] - a.x, y = Q[k * 3 + 1] - a.y; const u = x * e1.x + y * e1.y; return [u, Q[k * 3 + 2], x * nn.x + y * nn.y - bow(u)] })) }
  })
  const lanes = []
  for (let l = 0; l < LANES; l++) {
    const o = (l / (LANES - 1) - .5) * WIDE, sur = new Float64Array(N + 1).fill(-9), put = (u, w) => { const k = Math.round(u / len * N); if (k >= 0 && k <= N) sur[k] = Math.max(sur[k], w) }
    for (const t of tri) { const c = []; for (let i = 0; i < 3; i++) { const p = t[i], q = t[(i + 1) % 3], d = (p[2] - o) / (p[2] - q[2]); if ((p[2] - o) * (q[2] - o) < 0) c.push([p[0] + (q[0] - p[0]) * d, p[1] + (q[1] - p[1]) * d]) } if (c.length === 2) for (let s = 0; s <= 4; s++) put(c[0][0] + (c[1][0] - c[0][0]) * s / 4, c[0][1] + (c[1][1] - c[0][1]) * s / 4) }
    sur[0] = a.z; sur[N] = b.z; const hull = []; for (let k = 0; k <= N; k++) { if (sur[k] < -5) continue; while (hull.length > 1) { const [p, q] = hull.slice(-2); if ((sur[q] - sur[p]) * (k - p) <= (sur[k] - sur[p]) * (q - p)) hull.pop(); else break } hull.push(k) }
    let w = new Float64Array(N + 1); for (let i = 1; i < hull.length; i++) for (let k = hull[i - 1]; k <= hull[i]; k++) { const f = (k - hull[i - 1]) / (hull[i] - hull[i - 1]), h = sur[hull[i - 1]] * (1 - f) + sur[hull[i]] * f, gap = h - sur[k]; w[k] = gap < .06 ? h - gap * HUG * (1 - gap / .06 * .6) : h }
    for (let r = 0; r < 14; r++) { const c = w.slice(); for (let k = 1; k < N; k++) w[k] = (c[k - 1] + 2 * c[k] + c[k + 1]) / 4; for (let k = 1; k < N; k++) if (sur[k] > -5) w[k] = Math.max(w[k], sur[k]) } lanes.push({ o, w, sur })
  }
  for (let r = 0; r < 3; r++) { const c = lanes.map((q) => q.w.slice()); for (let l = 0; l < LANES; l++) for (let k = 0; k <= N; k++) { const p = c[Math.max(0, l - 1)][k], q = c[Math.min(LANES - 1, l + 1)][k]; lanes[l].w[k] = Math.max((p + 2 * c[l][k] + q) / 4, lanes[l].sur[k]) } }
  const pos = [], idx = [], at = (l, k) => { const q = lanes[l], u = k / N * len, h = q.o + bow(u); return new T.Vector3(a.x + e1.x * u + nn.x * h, a.y + e1.y * u + nn.y * h, q.w[k] + LIFT) }
  for (let k = 0; k <= N; k++) for (let l = 0; l < LANES; l++) { pos.push(...at(l, k).toArray()); if (k && l) { const i = k * LANES + l; idx.push(i - LANES - 1, i - LANES, i, i - LANES - 1, i, i - 1) } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals()
  const old = web.children.slice(0, 3), mesh = new T.Mesh(g, old[0].material); mesh.castShadow = mesh.receiveShadow = true; mesh.name = 'FittedBelt'; const edge = old[1].material; web.remove(...old); web.add(mesh); for (const l of [0, LANES - 1]) web.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(Array.from({ length: 46 }, (_, k) => at(l, k * 2))), 90, .0011, 5), edge)); return web
}
