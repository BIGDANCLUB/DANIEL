// DM-018 のカメラ。iso＝模型を斜め上から見る画（しるしを重ねる）。d＝見る向き（カメラのある側）。
import * as T from 'three'
import { AX, LEFT, RIGHT } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x }), HX = 15.4, TX = AX + 6.4
const iso = (x, z, w, d = [-.80, .60, -.52], o = {}) => { const v = new T.Vector3(...d).normalize(), fov = o.fov ?? 34, D = w / 2 / Math.tan(fov * Math.PI / 360) / .95; return { eye: [x + v.x * D, v.y * D, z + v.z * D], at: [x, 0, z], fov, radius: Math.max(14, Math.min(46, w * 1.05)), marks: true, ...o } }     // 斜め上から。w＝画面に入る広さのめやす（m）
export function cameraFor(set, name, u) {
  const W = (o, l) => o.localToWorld(new T.Vector3(...l)).toArray(), rel = (o, e, a, f, x) => lens(W(o, e), W(o, a), f, x), inside = (o, k, e, a, f) => rel(o, e, a, f, { glass: k, fill: .16, radius: 5 }), V = set.van, vx = V.position.x, vz = V.position.z
  const front = (o, k) => inside(o, k, [-.30, 1.36, .92 - .03 * u], [-.377, 1.20, .1], 50 - 4 * u), z = 1 - .05 * u
  switch (name) {
    case 'drop': return iso(29, 3.0, 28 - 2 * u); case 'dropLoop': return iso(29 + 5 * (1 - u) ** 2, 3.0, 28 + 9 * (1 - u) ** 2); case 'dropLow': return iso(22, 3.4, 17 - u); case 'dropWide': return iso(42, 2, 42 + 3 * u)
    case 'flow': return iso(26, 2.0, 32 * z); case 'flowNear': return iso(27 - 4 * u, 2.6, 18)
    case 'place': return iso(44, 4.6, 26 * z); case 'placeNear': return iso(43.4, 4.8, 13 * z)
    case 'alley': return iso(AX + 1.5, 7.2, 21 * z, [-.95, .75, -.36]); case 'alleyTop': return iso(AX + 9, 5.0, 38 * z); case 'alleyLow': return lens([AX - 8.8, 3.5, 3.5], [AX + 2.8, .5, 6.4], 48 - 2 * u)
    case 'sig': return lens([-3.5, 2.4, 2.8], [-10.4, 5.0, 5.3], 46 - 4 * u, { radius: 14, marks: true }); case 'sigPov': return lens([HX - 2.6, 2.1, 4.6], [-10.2, 3.6, 5.0], 42 - 3 * u, { radius: 16, marks: true })
    case 'head': return iso(HX + 1, 4.0, 24 * z); case 'headLow': return lens([HX - 7.6, 1.7, 2.6], [HX + 3, .9, 4.6], 44 - 2 * u); case 'longQ': return iso(HX + 16 + 5 * u, 3.6, 46 + 3 * u); case 'headSig': return iso(2, 4, 34 * z)
    case 'flower': return lens([HX + .7, 1.55, 6.3], [18.0, .80, 8.7], 48 - 6 * u, { radius: 6 })
    case 'right': return iso(38 - 4 * u, 2.6, 36); case 'rightLow': return lens([24, 2.0, -3.6], [34, .7, 3.6], 48 - 2 * u)
    case 'van': return iso(vx + 1, 2.4, 25 * z); case 'vanNear': return iso(vx, 1.75, 12.5 * z)
    case 'gap': return lens([vx - 4.2, 1.7, -5.6], [vx - 2.6, .85, 1.75], 60 - 3 * u, { marks: true }); case 'gapTop': return iso(vx - 2.4, 2.4, 14 * z, [-.55, 1.1, -.62]); case 'brakes': return iso(vx + 17, 2.8, 44 * z); case 'brakesLow': return lens([vx + 27, 3.0, -1.8], [vx + 10, .8, 2.6], 46 - 2 * u)
    case 'weave': return iso(vx + 1.5, 3.4, 22 * z); case 'weaveLow': return lens([vx - 9.6, 1.7, 1.6], [vx + 2, .8, 3.8], 48 - 2 * u); case 'cut': return lens([vx - 6.4, 2.0, 8.6], [vx + 3.6, .75, 4.4], 50 - 2 * u); case 'weaveTop': return iso(vx + 5, 3.4, 28 * z, [-.60, 1.2, -.55])
    case 'cross': return iso(-8, 2.4, 36 * z); case 'crossTop': return iso(-1, 1.2, 23 * z, [-.55, 1.15, -.62]); case 'vanWait': return iso(21, 2.6, 19 * z); case 'enter': return iso(6, 1.8, 24 * z); case 'enterLow': return lens([-9.6, 2.2, -4.6], [3.5, .8, 1.6], 50 - 2 * u)
    case 'boxLow': return lens([-8.4, 2.6, -7.6], [.4, .7, .8], 48 - 3 * u)
    case 'far': return lens([HX - 13 - 3 * u, 6.5 + 1.5 * u, -1.0], [HX + 62, 0, 3.2], 25 - 3 * u, { radius: 40 }); case 'grand': return iso(4 + 4 * u, 2, 44 + 26 * E(u), [-.72, 1.02, -.55]); case 'bothLow': return iso(13, 4.2, 30 * z, [-.70, .95, -.60]); case 'both': return iso(8, 2.6, 27 * z, [-.70, .95, -.60])
    case 'lift': return iso(8, 2.8, 24, [-.72, .80, -.60]); case 'out': return iso(22, 2.4, 34 * z); case 'end': return iso(31, 2.6, 28 + 12 * E(u))
    case 'kFront': return rel(V, [-.42, 1.44, 1.10], [-.44, 1.30, .10], 47 - 3 * u, { radius: 5, fill: .12 }); case 'kIn': return rel(V, [.32, 1.50, .92], [-.46, 1.28, .12], 47 - 3 * u, { radius: 5, fill: .12 }); case 'kWin': return rel(V, [-2.05, 1.52, .95 - .1 * u], [-.50, 1.33, .12], 38 - 2 * u, { radius: 5 })
    case 'tFront': return front(set.car, 'car'); case 'tSide': return inside(set.car, 'car', [.34, 1.40, .62], [-.42, 1.18, .08], 50 - 3 * u); case 'tWin': return inside(set.car, 'car', [-1.55, 1.42, .80], [-.36, 1.18, .08], 44 - 3 * u); case 'tClose': return inside(set.car, 'car', [-.32, 1.33, .78 - .03 * u], [-.377, 1.23, .1], 46 - 5 * u)
    case 'manF': return front(set.man, 'man'); case 'manSide': return inside(set.man, 'man', [.34, 1.42, .66], [-.42, 1.20, .08], 50 - 3 * u); case 'ladyF': return front(set.lady, 'lady'); case 'ladySide': return inside(set.lady, 'lady', [.34, 1.42, .66], [-.42, 1.20, .08], 50 - 3 * u)
    case 'mF': return inside(set.mina, 'mina', [-.30, 1.36, .84 - .03 * u], [-.377, 1.16, .1], 50 - 4 * u); case 'mClose': return inside(set.mina, 'mina', [-.33, 1.32, .72 - .03 * u], [-.377, 1.19, .1], 46 - 4 * u)
    default: throw Error('Unknown camera ' + name)
  }
}
function E(u) { return u * u * (3 - 2 * u) }
