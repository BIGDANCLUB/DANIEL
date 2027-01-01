// DM-024 の画（1080×1462）。front(人, 距離, 横, 高さ, 画角, 見る高さ)＝その人の正面から。car(目, 見る先)＝車の座標。
import * as T from 'three'
import { KS, MS, MY, TURN, TORII, KL, PL } from './cast.mjs'
import { SX, HIT } from './stage.mjs'
const lens = (eye, at, fov, x = {}) => ({ eye, at, fov, radius: 7, ...x })
export function cameraFor(set, name, u, id = '', s = {}) {
  const c = set.cast, n = parseInt(id), W = (o) => o.getWorldPosition(new T.Vector3())
  const front = (q, dist, side, dy, fov, ay = 0, yaw, x = {}) => { const p = W(c.head[q]), r = yaw ?? c.who[q].rotation.y, a = Math.sin(r), k = Math.cos(r); return lens([p.x + a * dist + k * side, p.y + .06 + dy, p.z + k * dist - a * side], [p.x, p.y + .06 + ay, p.z], fov, { radius: 5, ...x }) }
  const car = (e, a, fov, x = {}) => { const w = (v) => set.rig.car.localToWorld(new T.Vector3(...v)).toArray(); return lens(w(e), w(a), fov, { radius: 4, ...x }) }
  switch (name) {
    case 'selfie': { const q = u * u * (3 - 2 * u); return front('K', 1.95 - .55 * q, .95 - .85 * q, -.12 + .10 * q, 44 - 2 * q, -.13, Math.PI) }
    case 'twirl': { const a = Math.PI - .55 + .75 * u; return lens([KS[0] + 2.75 * Math.sin(a), .85 + .45 * u, KS[1] + 2.75 * Math.cos(a)], [KS[0], .98, KS[1]], 44, { no: ['M'] }) }
    case 'kWalk': { const p = c.K.actor.position; return lens([p.x + .85 - .35 * u, 1.18, p.z + 2.5 - .25 * u], [p.x - .10, 1.12, p.z], 44, { no: ['M'] }) }
    case 'orbit': { const e = Math.max(0, s.since(3) + .05), D = 3.55, q = Math.min(1, e / D), w = q < .12 ? q * q / .24 : q > .8 ? .84 - (1 - q) * (1 - q) / .4 : q - .06, W0 = w / .84, a = MY - .55 + (2 * Math.PI + .55) * Math.min(1, W0), r = 2.30 - .55 * Math.max(0, (q - .82) / .18); return lens([MS[0] + r * Math.sin(a), 1.05 + .38 * q, MS[1] + r * Math.cos(a)], [MS[0], .84 + .34 * Math.max(0, (q - .72) / .28), MS[1]], 46 - 4 * q, { radius: 6 }) }
    case 'kFull': return lens([SX + .75, 1.25, 16.2 + .2 * u], [SX - .15, 1.02, 20.2], 40)
    case 'mIn': return front('M', 1.75, .25, -.02, 41 - 3 * u, -.14, -.72, { no: ['K'] })
    case 'both': return lens([SX - 1.75, 1.45, 15.9 + .2 * u], [SX + .92, 1.12, 19.5], 40)
    case 'kHips': return front('K', 1.45, -.12, .0, 42 - 4 * u, -.10, Math.PI - .5, { no: ['M'] })
    case 'mLook': return front('M', 1.35, -.10, .0, 41 - 3 * u, -.07, -.72, { no: ['K'] })
    case 'zori': return lens([KS[0] - .25, .42, KS[1] - 1.25 + .06 * u], [KS[0], .12, KS[1]], 34, { radius: 3, no: ['M'] })
    case 'kSit': return car([-.16, 1.46, 1.20 - .06 * u], [-.36, 1.21, .1], 47, { no: ['M'], glass: 1 })
    case 'kid': return car([.13, 1.66, -1.22 + .04 * u], [.16, 1.0, -.05], 62, { no: ['M'], glass: 1 })
    case 'mWalk': { const p = c.M.actor.position; return lens([p.x + 1.35, 1.35, p.z - 2.9], [p.x - .25, 1.0, p.z], 42) }
    case 'mGo': return front('M', 1.7, -.35, .0, 40 - 3 * u, -.12, Math.PI)
    case 'sleeve': return car([.34, 1.40, 1.02], [-.40, 1.04, .30], 52, { glass: 1 })
    case 'kFront': return car([-.36 + (n === 14 ? .010 * Math.sin((s.t ?? 0) * 57) : 0), 1.45, 1.22 - .10 * u], [-.36, n === 8 || n === 12 ? 1.17 : 1.21, .1], 46 - 3 * u, { glass: 1 })
    case 'side': return car([.98, 1.30, .28], [-.42, 1.08, .12], 52, { glass: 1 })
    case 'drive': return car([-2.2, 1.35, 5.2 - .3 * u], [-.1, .95, .3], 38)
    case 'pedal': case 'slip': return lens([599.835, .175, .41 - .02 * u], [600.005, .128, -.045], 38, { radius: 1.5 })
    case 'torii': return lens([TORII[0] + .9, 1.5, TORII[1] + 5.2 - .3 * u], [TORII[0], 1.75, TORII[1] - 4], 46, { radius: 9, no: ['K'] })
    case 'mBow': return front('M', 1.75, .30, -.05, 41 - 3 * u, -.13, Math.PI, { no: ['K'] })
    case 'lotIn': return lens([3.4, 1.55, 3.2], [-.1, .95, 12.5 - 3 * u], 42, { radius: 10 })
    case 'park': return lens([-10.6, 2.0, -3.6], [-6.4, .7, .9], 44, { radius: 9 })
    case 'dash': return lens([-15.9, 1.35, -5.2], [set.wagon.position.x - .7, .75, .9], 50, { radius: 10 })
    case 'crash': { const e = Math.max(0, (s.ct ?? 0) - HIT), q = e > 0 ? .055 * Math.exp(-e * 6) : 0, w = q * Math.sin(e * 62), y = q * Math.sin(e * 47 + 1); return lens([-17.9 + w, 1.25 + y, -4.9 + .2 * u], [-20.2 + w, .74 + y, .9], 47, { radius: 8 }) }
    case 'mTurn': return front('M', 1.55, .10, .0, 43 - 6 * u, -.09, -.80, { no: ['K'] })
    case 'bent': return lens([-18.9 + .1 * u, 1.45, -2.9], [-20.2, .55, .85], 46, { radius: 6, no: ['M'] })
    case 'kWin': return car([-1.75, 1.40, .62], [-.42, 1.26, .14], 40 - 3 * u, { no: ['M'] })
    case 'mJito': return front('M', 1.30, -.10, .0, 41 - 5 * u, -.05, -.80, { no: ['K'] })
    case 'mSigh': return front('M', 1.45, .24, -.02, 41 - 3 * u, -.10, -.80, { no: ['K'] })
    case 'mFar': return front('M', 1.65, -.20, .0, 42 - 3 * u, -.12, -.80, { no: ['K'] })
    case 'far': return lens([TURN[0] + 1.55, 1.62, TURN[1] - 2.2 + .15 * u], [-15.4, 1.0, -3.0], 40, { radius: 9 })
    case 'kShock': return front('K', 1.75, .05, .0, 44 - 5 * u, -.04, Math.PI + .35, { no: ['M'] })
    case 'mFirm': return front('M', 1.35, .12, .0, 40 - 3 * u, -.07, 1.75, { no: ['K'] })
    case 'kFold': return front('K', 1.55 - .1 * u, -.10, .0, 43 - 3 * u, -.13, Math.PI + .35, { no: ['M'] })
    case 'pRun': { const p = c.who.P.position; return lens([p.x - 2.3, 1.45, p.z - .75], [p.x, 1.32, p.z], 42, { no: ['K', 'M'] }) }
    case 'duo': return lens([-19.35 + .15 * u, 1.55, -4.6], [-16.9, 1.22, -2.75], 40, { radius: 8, no: ['M'] })
    case 'duo2': return lens([-12.9 - .2 * u, 1.45, -4.9], [-16.4, 1.16, -2.72], 44, { radius: 8, no: ['M'] })
    case 'kPoint': return front('K', 1.70 - .25 * u, .16, .0, 42 - 4 * u, -.09, undefined, { no: ['M', 'P'] })
    case 'kYell': return front('K', 1.18 - .16 * u + .008 * Math.sin((s.t ?? 0) * 53), -.10, .02, 42 - 4 * u, -.02, undefined, { no: ['M', 'P'] })
    case 'pCalm': return front('P', 1.60, -.18, .0, 41 - 3 * u, -.10, undefined, { no: ['K', 'M'] })
    case 'pJito': return front('P', 1.25 - .12 * u, .05, .0, 40 - 4 * u, -.03, undefined, { no: ['K', 'M'] })
    case 'kGlare': return front('K', 1.45 - .1 * u, -.22, .0, 41 - 3 * u, -.07, undefined, { no: ['M', 'P'] })
    case 'kSulk': return front('K', 1.40, .25, .0, 41 - 4 * u, -.08, undefined, { no: ['M', 'P'] })
    case 'kDroop': return front('K', 1.30, .38, -.12, 41 - 4 * u, -.07, Math.PI + .35, { no: ['M'] })
    case 'end': return lens([-10.2 - .2 * u, 1.55, -7.9 + .25 * u], [-14.9, .98, -2.75], 42, { radius: 9 })
    default: throw Error('no camera ' + name)
  }
}
