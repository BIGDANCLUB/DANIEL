// DM-019 のカメラ。iso＝斜め上から（しるしを重ねる）。車内は、その車の中から。
import * as T from 'three'
import { XM, X2, LEFT, RIGHT, RX, RZ, VSTOP } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 9, ...x }), E = (u) => u * u * (3 - 2 * u)
const iso = (x, z, w, d = [-.80, .60, -.52], o = {}) => { const v = new T.Vector3(...d).normalize(), fov = o.fov ?? 34, D = w / 2 / Math.tan(fov * Math.PI / 360) / .95; return { eye: [x + v.x * D, v.y * D, z + v.z * D], at: [x, 0, z], fov, radius: Math.max(14, Math.min(46, w * 1.05)), marks: true, ...o } }
export function cameraFor(set, name, u, t = 0, n = 0) {
  const W = (o, l) => o.localToWorld(new T.Vector3(...l)).toArray(), rel = (o, e, a, f, x) => lens(W(o, e), W(o, a), f, x), inside = (o, k, e, a, f) => rel(o, e, a, f, { glass: k, fill: .16, radius: 5 }), V = set.van, vx = V.position.x, vz = V.position.z, m = set.mina, a = set.amb, ax = a.position.x, z = 1 - .05 * u, front = (o, k) => inside(o, k, [-.30, 1.36, .92 - .03 * u], [-.377, 1.20, .1], 50 - 4 * u)
  const boom = n === 20 || n === 21 ? .5 + .5 * Math.sin(t * 7) : 0, shake = (c, q = 1) => { c.eye[1] += .016 * q * Math.sin(t * 71) * boom; c.eye[2] += .016 * q * Math.sin(t * 57) * boom; c.at[1] += .02 * q * Math.sin(t * 63 + 1) * boom; return c }
  switch (name) {
    // 水無瀬
    case 'mF': return inside(m, 'mina', [-.27, 1.35, .86 - .03 * u], [-.377, 1.175, .1], 50 - 4 * u); case 'mClose': return inside(m, 'mina', [-.31, 1.32, .74 - .04 * u], [-.377, 1.20, .1], 46 - 4 * u); case 'mLeft': return inside(m, 'mina', [.34, 1.38, .66 - .04 * u], [-.40, 1.17, .08], 48 - 3 * u); case 'mWin': return inside(m, 'mina', [-1.5, 1.38, .85], [-.36, 1.15, .08], 42 - 3 * u)
    // その1
    case 'behind': return lens([XM - 6.0 + .4 * u, 2.15, 3.3], [XM + 22, 1.3, 2.7], 40 - 3 * u, { radius: 24 }); case 'jam': return iso(XM + 3, 3.4, 30 * z); case 'jamWide': return iso(XM + 11, 3.2, 44 * z)
    case 'gap': return iso(XM - 6, 4.0, 22 * z); case 'gapLow': return lens([XM - 11 - u, 1.7, 1.2], [XM, .8, 5.0], 48 - 3 * u, { marks: true, radius: 12 }); case 'merge': return iso(XM - 7, 3.4, 23 * z); case 'mergeLow': return lens([XM - 19, 2.0, 4.6], [XM - 5, .8, 3.2], 42 - 3 * u, { radius: 14 }); case 'clear': return iso(XM + 1, 2.8, 36 * z)
    case 'manF': return front(set.man, 'man'); case 'ambPass': return lens([XM - 14.5, 1.45, .1], [Math.max(ax, XM - 8), 1.35, 1.9], 50 - 2 * u, { radius: 14 }); case 'ambTop': return iso(ax - 2, 2.6, 22); case 'ambRear': return lens([XM + 5, 1.9, .9], [Math.min(ax, XM - 4), 1.3, 1.9], 44, { radius: 16 })
    // その2
    case 'stuck': return iso(X2 + 3, 3.4, 30 * z); case 'splitL': return iso(X2 + 1, 4.2, 23 * z); case 'splitR': return iso(X2 + 2, 2.6, 23 * z); case 'split': return iso(X2 + 6, 3.5, 38 * z); case 'moses': return lens([X2 - 13 + 1.0 * u, 3.0, 3.5], [X2 + 18, 1.0, 3.5], 42 - 2 * u, { radius: 26 }); case 'ladyF': return front(set.lady, 'lady')
    // その3
    case 'enter': return iso(m.position.x - 1, 3.0, 28 * z); case 'cross': return iso(-1, 2.6, 30 * z); case 'crossBig': return iso(-5, 2.8, 36 * z); case 'exit': return iso(-13, 4.2, 27 * z); case 'crossLow': return lens([-24 + u, 1.9, 1.6], [-4, .9, 4.4], 46 - 2 * u, { radius: 18 })
    // その4
    case 'lane': return iso(.2, 39, 24 * z, [-.30, .92, -.55]); case 'laneTop': return iso(.1, 40.6, 25 * z, [-.05, 1.2, -.40]); case 'laneLow': return lens([-1.3, 2.0, 21 + u], [.4, .9, 42], 46 - 2 * u, { radius: 16 }); case 'laneBack': return lens([-.4, 2.3, 56 - u], [.3, .9, 34], 48, { radius: 16 })
    // オチ
    case 'empty': return lens([XM + 5.4, 2.3, 3.0], [XM - 24, .4, 1.9], 50 - 4 * u, { marks: true, radius: 22 }); case 'kFront': return rel(V, [-.42, 1.44, 1.10], [-.44, 1.30, .10], 47 - 3 * u, { radius: 5, fill: .12 }); case 'kIn': return rel(V, [.32, 1.50, .92], [-.46, 1.28, .12], 47 - 3 * u, { radius: 5, fill: .12 }); case 'kEars': return shake(rel(V, [-.36, 1.45, 1.02 - .1 * u], [-.44, 1.30, .10], 48 - 4 * u, { radius: 5, fill: .12 }), .5)
    case 'dart': return iso(vx - 2, 3.0, 24 * z); case 'dartLow': return lens([vx - 10.5, 1.7, 3.9], [vx + 1, .9, 3.0], 46 - 2 * u, { radius: 14 }); case 'passBy': return iso(XM - 3, 3.2, 24 * z); case 'stopLow': return lens([VSTOP - 5.2, 2.0, 7.0], [VSTOP + 2.6, 1.05, 1.9], 58 - 3 * u, { radius: 13 }); case 'block': return iso(VSTOP + 3, 2.8, 24 * z)
    case 'nose': return shake(lens([VSTOP - 7.0 + .8 * u, 1.55, 3.6], [VSTOP + 4, 1.45, 1.7], 46 - 5 * u, { radius: 12, marks: true }), .6); case 'speaker': return shake(rel(a, [.9, 2.15, 5.2 - .8 * u], [-.05, 2.05, 2.3], 44 - 4 * u, { radius: 8, marks: true }), .5); case 'blockWave': return shake(iso(VSTOP + 3.4, 2.4, 21 * z), 2)
    case 'crew': return rel(a, [-.40, 1.92, 2.95], [-.454, 1.62, 1.45], 34, { radius: 5, fill: .1 });
    case 'giveWay': return iso(VSTOP + 1, 3.0, 25 * z); case 'giveLow': return lens([VSTOP - 10, 1.7, 2.6], [VSTOP + 3, 1.0, 3.2], 46, { radius: 14 })
    // 道のわき
    case 'pFace': return lens([RX - .34, 1.72, RZ - .40], [RX + .02, 1.67, RZ - 1.62], 46 - 3 * u, { radius: 5, no: ['S'] }); case 'side': return lens([RX - 3.9 + .3 * u, 1.85, RZ - .9], [RX + .4, 1.22, RZ - .85], 52 - 2 * u, { radius: 10 }); case 'roadside': return lens([RX - 5.4, 2.5, RZ + .5], [RX + 2.2, 1.0, RZ - 2.4], 50 - 3 * u, { radius: 16 })
    case 'kClose': return lens([RX - .10, 1.74, RZ - 1.25], [RX, 1.67, RZ - .1], 42 - 4 * u, { radius: 5, no: ['cop'] }); case 'ticket': return lens([RX - .42, 1.66, RZ - .02], [RX - .02, 1.48, RZ - 1.4], 46 - 4 * u, { radius: 5, no: ['S'] }); case 'kStand': return lens([RX - .30, 1.68, RZ - 1.72], [RX, 1.52, RZ - .1], 42 - 3 * u, { radius: 6, no: ['cop'] }); case 'glare': return inside(set.man, 'man', [.36, 1.38, .60], [-.40, 1.20, .1], 48 - 4 * u)
    case 'kSky': return lens([RX - .30, .66, RZ - 1.68], [RX, 1.22, RZ - .22], 52 - 4 * u, { radius: 6, no: ['cop'] }); case 'zoom': { const q = 1 - (1 - u) ** 2.6; return lens([RX - .9 - 2.1 * q, 1.7 + 3.5 * q, RZ - 2.0 - 3.5 * q], [RX - .1 * q, 1.1 + .25 * q, RZ - .2 - .5 * q], 50 + 4 * q, { radius: 9 + 12 * q }) }
    default: throw Error('Unknown camera ' + name)
  }
}
