// 現場のおじさん：こわもての顔＋作業ジャンパー（前を閉じた形・反射材）＋首のタオル＋ヘルメット
import * as T from 'three'
import { person } from '../lot3d/cast.mjs'
import { cap } from '../burger3d/cast.mjs'
import { applyCastLook } from '../cpp_avatar/cast_v2/look.mjs'
const { PI, sin, cos, max, min, abs, hypot, atan2, round, floor } = Math
const plain = (m, c) => { const n = new T.MeshStandardMaterial({ color: c, roughness: .92, side: T.DoubleSide }); n.toneMapped = false; n.name = m.name; return n }
export async function ojisan(url, sun) {
  const p = await person(url); applyCastLook('kowamote', p.r, { sun }); const ORANGE = 0xf0701c, torso = []; let cloth = null, host = null
  p.r.traverse((o) => { if (!o.isMesh) return; const mn = [o.material].flat()[0].name; if (/^04__/.test(o.name) || /^08__.*_[34]$/.test(o.name) || /^10__.*_4$/.test(o.name)) { o.visible = false; return }
    if (/^10__/.test(o.name) && !/Contour/.test(mn)) { torso.push(o); host ??= o; o.visible = false } else if (/^10__/.test(o.name)) o.visible = false
    if (/^11__/.test(o.name) && /Tailoring/.test(mn)) { cloth = plain([o.material].flat()[0], ORANGE); o.material = cloth } else if (/^11__/.test(o.name) && /Fine lines/.test(mn)) o.visible = false
    if (/^17__/.test(o.name) && /Tailoring|Two sided/.test(mn)) o.material = plain([o.material].flat()[0], 0x33425f) })
  // 上着：スーツの胴を、角度×高さで測って、1枚のなめらかな殻にする（重みは、いちばん近い点から写す）
  const N = 72, Y0 = .955, Y1 = 1.665, M = 44, R = Array.from({ length: M + 1 }, () => Array(N).fill(0)), pts = []
  for (const o of torso) { const g = o.geometry, P = g.attributes.position, I = g.attributes.skinIndex, W = g.attributes.skinWeight; for (let i = 0; i < P.count; i++) { const v = [P.getX(i), P.getY(i), P.getZ(i)]; pts.push([v, o, i]); const j = round((v[1] - Y0) / (Y1 - Y0) * M), k = (round((atan2(v[0], v[2] - .03) + PI) / (2 * PI) * N) + N) % N; if (j >= 0 && j <= M) R[j][k] = max(R[j][k], hypot(v[0], v[2] - .03)) } void I; void W }
  for (let j = 0; j <= M; j++) for (let k = 0; k < N; k++) if (!R[j][k]) { let b = 0; for (let d = 1; d < 10 && !b; d++) b = max(R[j][(k + d) % N], R[j][(k + N - d) % N], R[max(0, j - d)][k], R[min(M, j + d)][k] ); R[j][k] = b }
  for (let q = 0; q < 5; q++) { const S = R.map((r) => [...r]); for (let j = 0; j <= M; j++) for (let k = 0; k < N; k++) { const a = (S[j][(k + N - 1) % N] + S[j][(k + 1) % N] + S[max(0, j - 1)][k] + S[min(M, j + 1)][k]) / 4; R[j][k] = max(q < 2 ? S[j][k] : 0, S[j][k] * .4 + a * .6) } }
  for (let j = 0; j <= M; j++) { const y = Y0 + (Y1 - Y0) * j / M; if (y > 1.575) for (let k = 0; k < N; k++) R[j][k] = min(R[j][k], .325 - (.325 - .100) * ((y - 1.575) / (Y1 - 1.575)) ** .85) }      // 肩から首へ、なだらかに細く
  const pos = [], uv = [], idx = [], si = [], sw = []
  for (let j = 0; j <= M; j++) for (let k = 0; k <= N; k++) { const a = k / N * 2 * PI - PI, r = R[j][k % N] + .009, v = [sin(a) * r, Y0 + (Y1 - Y0) * j / M, .03 + cos(a) * r]; pos.push(...v); uv.push(k / N, j / M); let best = 9, w = null; for (const q of pts) { const d = (q[0][0] - v[0]) ** 2 + (q[0][1] - v[1]) ** 2 + (q[0][2] - v[2]) ** 2; if (d < best) { best = d; w = q } } const G = w[1].geometry; for (let c = 0; c < 4; c++) { si.push(G.attributes.skinIndex.getComponent(w[2], c)); sw.push(G.attributes.skinWeight.getComponent(w[2], c)) } }
  for (let j = 0; j < M; j++) for (let k = 0; k < N; k++) { const a = j * (N + 1) + k; idx.push(a, a + 1, a + N + 1, a + 1, a + N + 2, a + N + 1) }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setAttribute('skinIndex', new T.Uint16BufferAttribute(si, 4)); g.setAttribute('skinWeight', new T.Float32BufferAttribute(sw, 4)); g.setIndex(idx); g.computeVertexNormals()
  const cv = document.createElement('canvas'); cv.width = 2048; cv.height = 1024; const c = cv.getContext('2d'), Y = (y) => 1024 * (1 - (y - Y0) / (Y1 - Y0)); c.fillStyle = '#fff'; c.fillRect(0, 0, 2048, 1024); c.fillStyle = '#8d4415'
  const band = (y, h) => { c.fillStyle = '#39485e'; c.fillRect(0, Y(y + h) - 5, 2048, Y(y) - Y(y + h) + 10); c.fillStyle = '#eef3dc'; c.fillRect(0, Y(y + h), 2048, Y(y) - Y(y + h)) }
  // 下地は白でなくオレンジを直接ぬる（反射材を白く残すため）
  c.fillStyle = '#f0701c'; c.fillRect(0, 0, 2048, 1024); band(1.115, .045); c.fillStyle = '#39485e'; c.fillRect(0, Y(.992), 2048, 60); c.fillStyle = '#7a3108'; c.fillRect(1020, 0, 8, 1024); for (let y = 0; y < 1024; y += 14) { c.fillStyle = '#d9d2c0'; c.fillRect(1018, y, 12, 6) }
  for (const s of [-1, 1]) { const x = 1024 + s * 190; c.fillStyle = '#eef3dc'; c.fillRect(x - 24, 0, 48, Y(1.16)); c.strokeStyle = '#39485e'; c.lineWidth = 5; c.strokeRect(x - 24, -6, 48, Y(1.16) + 1); c.strokeStyle = '#8d3b0a'; c.lineWidth = 6; c.strokeRect(1024 + s * 105 - 48, Y(1.40), 96, 120); c.beginPath(); c.moveTo(1024 + s * 105 - 48, Y(1.40) + 34); c.lineTo(1024 + s * 105 + 48, Y(1.40) + 34); c.stroke() }
  const tx = new T.CanvasTexture(cv); tx.colorSpace = T.SRGBColorSpace; tx.anisotropy = 8; const mat = plain([host.material].flat()[0], 0xffffff); mat.map = tx
  const J = new T.SkinnedMesh(g, mat); J.name = 'WorkJacket'; J.bind(host.skeleton, host.bindMatrix); J.frustumCulled = false; J.castShadow = true; host.parent.add(J); J.position.copy(host.position); J.quaternion.copy(host.quaternion); J.scale.copy(host.scale)
  // 首のタオル
  const towel = new T.Group(), tm = new T.MeshStandardMaterial({ color: 0xf4f4ee, roughness: .95, side: T.DoubleSide }); tm.toneMapped = false; const ring = (rx, rz, y, tilt, r) => { const c = new T.CatmullRomCurve3(Array.from({ length: 16 }, (_, i) => { const a = i / 16 * 2 * PI; return new T.Vector3(sin(a) * rx, y - cos(a) * tilt, .028 + cos(a) * rz) }), true), t = new T.Mesh(new T.TubeGeometry(c, 72, r, 12, true), tm); t.castShadow = true; towel.add(t) }; ring(.108, .118, 1.668, .016, .017); ring(.118, .133, 1.648, .022, .016)
  p.r.updateMatrixWorld(true); const chest = p.b('upperChest') ?? p.b('chest'); p.r.add(towel); towel.updateMatrixWorld(true); chest.attach(towel)
  const h = cap(p, 0xf6c21a, 0xf6c21a, { drop: .088, pad: .016, lift: .024, len: .034 }); h.children.at(-1).visible = false
  return p
}
